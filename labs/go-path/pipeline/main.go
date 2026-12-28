package main

import (
	"context"
	"fmt"
)

func produce(ctx context.Context, input []int) (<-chan int, <-chan struct{}) {
	out := make(chan int, 2)
	done := make(chan struct{})
	go func() {
		defer close(done)
		defer close(out)
		for _, value := range input {
			if ctx.Err() != nil {
				return
			}
			select {
			case <-ctx.Done():
				return
			case out <- value:
			}
		}
	}()
	return out, done
}

func main() {
	out, done := produce(context.Background(), []int{1, 2, 3, 4})
	for id := range out {
		fmt.Print(id)
	}
	<-done
	fmt.Println(" drained")

	ctx, cancel := context.WithCancel(context.Background())
	out, done = produce(ctx, []int{1, 2, 3, 4, 5, 6})
	first := <-out
	cancel()
	<-done
	fmt.Println("first", first, "stopped")
}
