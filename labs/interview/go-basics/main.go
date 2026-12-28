// 只使用标准库。观察闭包、清理顺序，以及并发任务在什么地方报告错误。
package main

import (
	"fmt"
	"strings"
	"unicode/utf8"
)

// 先把动作记下来，退出循环后才调用。这样不会把调度顺序误认为语言语义。
func loopValues(declare bool) []int {
	var tasks []func() int
	ids := []int{1, 2, 3}
	if declare {
		for _, id := range ids {
			tasks = append(tasks, func() int { return id })
		}
	} else {
		var id int
		for _, id = range ids {
			tasks = append(tasks, func() int { return id })
		}
	}
	var got []int
	for _, run := range tasks {
		got = append(got, run())
	}
	return got
}

func deferTrace() (log []int) {
	id := 7
	save := func(v int) { log = append(log, v) }
	defer save(id)              // 登记时已经把 7 作为参数保存
	defer func() { save(id) }() // 这个闭包结束时才读取 id
	id = 8
	return // 先登记的动作最后执行，两个动作均可修改命名返回值
}

func oneJob(id int) (result string) {
	// 隔离范围是一次任务。恢复后向调用者报告失败，外面的循环仍可处理下一项。
	defer func() {
		if err := recover(); err != nil {
			result = fmt.Sprintf("failed(%v)", err)
		}
	}()
	if id == 2 {
		panic("sample") // 教学故障，真实的输入错误应正常返回 error
	}
	return fmt.Sprintf("ok(%d)", id)
}

func batch() string {
	done := make(chan string, 1)
	go func() {
		var results []string
		for _, id := range []int{1, 2, 3} {
			results = append(results, oneJob(id))
		}
		done <- strings.Join(results, ",")
	}()
	return <-done
}

// 上层已经约定入参必须是合法 UTF-8。若截断点在一个码点中间，回退到开头。
func prefix(s string, limit int) (string, bool) {
	if limit < 0 || !utf8.ValidString(s) {
		return "", false
	}
	if limit >= len(s) {
		return s, true
	}
	for limit > 0 && !utf8.RuneStart(s[limit]) {
		limit--
	}
	return s[:limit], true // 子串可能保留原始字符串的存储
}

func main() {
	fmt.Println("loops", loopValues(true), loopValues(false))
	fmt.Println("defer", deferTrace())
	fmt.Println("jobs", batch())
	a, _ := prefix("房A", 3)
	b, _ := prefix("A房", 3)
	fmt.Printf("name %d %d %s %s\n", len("房A"), utf8.RuneCountInString("房A"), a, b)
}
