package handoff

import (
	"fmt"
	"sync"
	"testing"
)

func TestLateWriter(t *testing.T) {
	d := new(Directory)
	a, ok := d.Acquire("A", 10)
	if !ok || !d.Apply(a, 0, "A first") {
		t.Fatal("first")
	}
	d.Advance(9)
	if _, ok := d.Acquire("B", 10); ok {
		t.Fatal("early ownership")
	}
	d.Advance(1)
	if d.Apply(a, 1, "expired") {
		t.Fatal("expired at boundary")
	}
	b, ok := d.Acquire("B", 10)
	if !ok || b.Epoch <= a.Epoch {
		t.Fatal("handoff")
	}
	// A still has the correct data version. Only checking that version would accept A.
	if d.Apply(a, 1, "late") {
		t.Fatal("old owner changed state")
	}
	if !d.Apply(b, 1, "B second") || d.Apply(b, 1, "B duplicate") {
		t.Fatal("wrong version")
	}
	d.Advance(10)
	c, ok := d.Acquire("A", 10)
	if !ok || d.Apply(a, 2, "old A") || !d.Apply(c, 2, "new A") {
		t.Fatal("same name, different generation")
	}
	name, v := d.Read()
	t.Logf("epochs=%d,%d,%d title=%s version=%d", a.Epoch, b.Epoch, c.Epoch, name, v)
	if name != "new A" || v != 3 {
		t.Fatal(name, v)
	}
}
func TestContenders(t *testing.T) {
	d := new(Directory)
	const n = 16
	start := make(chan struct{})
	answers := make(chan bool, n)
	var wg sync.WaitGroup
	wg.Add(n)
	for i := 0; i < n; i++ {
		go func(j int) { defer wg.Done(); <-start; _, ok := d.Acquire(fmt.Sprint(j), 10); answers <- ok }(i)
	}
	close(start)
	wg.Wait()
	close(answers)
	count := 0
	for ok := range answers {
		if ok {
			count++
		}
	}
	if count != 1 {
		t.Fatal(count)
	}
}
