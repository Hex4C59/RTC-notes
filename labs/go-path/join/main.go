package main

import "fmt"

func left(capacity int, used int) (int, bool) {
	if capacity < 0 || used < 0 || used > capacity {
		return 0, false
	}
	return capacity - used, true
}

func main() {
	for _, used := range []int{1, 2, 3} {
		free, ok := left(2, used)
		if !ok {
			fmt.Println("invalid", used)
			continue
		}
		fmt.Println("free", free)
	}
}
