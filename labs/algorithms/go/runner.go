package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	r := bufio.NewReader(os.Stdin)
	var name string
	var k, n int
	for {
		if _, err := fmt.Fscan(r, &name, &k, &n); err != nil {
			return
		}
		if n < 0 || n > 100000 {
			os.Exit(2)
		}
		a := make([]int, n)
		for i := range a {
			if _, err := fmt.Fscan(r, &a[i]); err != nil {
				os.Exit(2)
			}
		}
		result := solve(name, k, a)
		fmt.Print(len(result))
		for _, x := range result {
			fmt.Print(" ", x)
		}
		fmt.Println()
	}
}
