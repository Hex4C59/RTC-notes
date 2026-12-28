package main

import (
	"encoding/json"
	"fmt"
	"strconv"
	"strings"
	"testing"
)

// room 示例只对本题约定的小写字段生效。生产接口还要约定未知字段、重复键等处理规则。
type roomChange struct {
	Room int64           `json:"room"`
	Wait json.RawMessage `json:"wait_ms"`
}

func TestRoomNumber(t *testing.T) {
	const input = `{"room":9007199254740993,"wait_ms":0}`
	const expected int64 = 1<<53 + 1
	var loose map[string]any
	if err := json.Unmarshal([]byte(input), &loose); err != nil {
		t.Fatal(err)
	}
	rounded, ok := loose["room"].(float64)
	if !ok || int64(rounded) != expected-1 {
		t.Fatalf("loose: %v", loose)
	}

	// 有明确范围时按目标类型读。越界要看错误，不能继续使用半份结果。
	var typed roomChange
	if err := json.Unmarshal([]byte(input), &typed); err != nil || typed.Room != expected {
		t.Fatalf("typed: %v %v", typed, err)
	}
	var tooLarge roomChange
	if err := json.Unmarshal([]byte(`{"room":9223372036854775808}`), &tooLarge); err == nil {
		t.Fatal("accepted overflow")
	}

	// 不知道所有字段类型时，先保留数字的文本，再检查本字段能否转为整数。
	d := json.NewDecoder(strings.NewReader(input))
	d.UseNumber()
	var fields map[string]any
	if err := d.Decode(&fields); err != nil {
		t.Fatal(err)
	}
	number, ok := fields["room"].(json.Number)
	if !ok {
		t.Fatalf("number type: %T", fields["room"])
	}
	exact, err := number.Int64()
	if err != nil || exact != expected {
		t.Fatalf("number: %v %v", exact, err)
	}
	if _, err := json.Number("9.5").Int64(); err == nil {
		t.Fatal("accepted fractional room")
	}
	t.Logf("float=%.0f typed=%d number=%d", rounded, typed.Room, exact)
}

// 每次都从新对象解码。缺失保留原配置，null 删除覆盖值，0 是明确的零毫秒。
func action(raw string) (string, error) {
	var change roomChange
	if err := json.Unmarshal([]byte(raw), &change); err != nil {
		return "", err
	}
	switch string(change.Wait) {
	case "":
		return "keep", nil
	case "null":
		return "clear", nil
	}
	var ms int64
	if err := json.Unmarshal(change.Wait, &ms); err != nil {
		return "", err
	}
	if ms < 0 {
		return "", fmt.Errorf("negative wait: %d", ms)
	}
	return "set=" + strconv.FormatInt(ms, 10), nil
}

func TestPatch(t *testing.T) {
	for _, c := range []struct{ input, want string }{
		{`{}`, "keep"}, {`{"wait_ms":null}`, "clear"}, {`{"wait_ms":0}`, "set=0"},
		{`{"wait_ms":25}`, "set=25"}, {`{"wait_ms":-1}`, ""}, {`{"wait_ms":1.3}`, ""},
		{`{"wait_ms":"0"}`, ""}, {`{`, ""},
	} {
		got, err := action(c.input)
		if (err != nil) != (c.want == "") || got != c.want {
			t.Errorf("%s -> %q %v", c.input, got, err)
		}
		t.Logf("%s -> %s error=%t", c.input, got, err != nil)
	}
}

// 跟踪三个对象，验证一次漏标。这里只模拟引用变化，绝不操作运行时内部数据。
func movingReference(barrier bool) (reachable, marked bool) {
	const a, b, c = 0, 1, 2
	// A、B 都是入口。A 已扫描，B 还在排队，C 只由 B 引用。-1 表示空指针。
	edge := [3]int{-1, c, -1}
	seen := [3]bool{true, true, false}
	pending := []int{b}
	shade := func(n int) {
		if n >= 0 && !seen[n] {
			seen[n] = true
			pending = append(pending, n)
		}
	}
	// 先把 C 交给 A，再删掉 B 的旧引用。只演示删除一侧记录旧指针的作用。
	edge[a] = edge[b]
	if barrier {
		shade(edge[b])
	}
	edge[b] = -1
	for len(pending) > 0 {
		n := pending[0]
		pending = pending[1:]
		shade(edge[n])
	}
	return edge[a] == c || edge[b] == c, seen[c]
}

func TestMark(t *testing.T) {
	for _, on := range []bool{false, true} {
		reachable, marked := movingReference(on)
		if !reachable || marked != on {
			t.Fatalf("barrier=%t reachable=%t marked=%t", on, reachable, marked)
		}
		t.Logf("record_old=%t reachable=%t marked=%t", on, reachable, marked)
	}
}

// 不靠 sleep 猜测调度。先用非阻塞发送证明队列满，再取出第一项，最后等发送方退出。
func TestSecondSend(t *testing.T) {
	jobs := make(chan int, 1)
	jobs <- 7
	select {
	case jobs <- 8:
		t.Fatal("second send succeeded while full")
	default:
		t.Log("full: second would wait")
	}
	// started 只说明准备发送，不承诺已经进入运行时等待队列。
	started := make(chan struct{})
	done := make(chan struct{})
	go func() { close(started); jobs <- 8; close(done) }()
	<-started
	select {
	case <-done:
		t.Fatal("completed before first receive")
	default:
	}
	first := <-jobs
	<-done
	second := <-jobs
	if first != 7 || second != 8 {
		t.Fatalf("order=%d,%d", first, second)
	}
	t.Logf("first=%d second=%d", first, second)
}
