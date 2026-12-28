package main

import (
	"context"
	"reflect"
	"testing"
	"time"
)

func TestDrain(t *testing.T) {
	want := []int{1, 2, 3, 4}
	out, done := produce(context.Background(), want)
	var got []int
	for n := range out {
		got = append(got, n)
	}
	<-done
	if !reflect.DeepEqual(got, want) {
		t.Fatal(got)
	}
}
func TestCancelFull(t *testing.T) {
	for i := 0; i < 50; i++ {
		ctx, cancel := context.WithCancel(context.Background())
		out, done := produce(ctx, []int{1, 2, 3, 4, 5, 6})
		if first := <-out; first != 1 {
			t.Fatal(first)
		}
		cancel()
		select {
		case <-done:
		case <-time.After(2 * time.Second):
			t.Fatal("worker did not exit")
		}
		left := 0
		for range out {
			left++
		}
		if left > 2 {
			t.Fatal("over limit")
		}
	}
}
