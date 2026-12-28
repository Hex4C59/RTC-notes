package main

import (
	v "example.org/checkview"
	"fmt"
	"io"
	"os"
)

func replay(f io.Reader) error {
	c := v.New()
	for {
		var n v.Notice
		num, err := fmt.Fscan(f, &n.Session, &n.Version, &n.Full, &n.Value)
		if num == 0 && err == io.EOF {
			return nil
		}
		if err != nil {
			return fmt.Errorf("bad input: %w", err)
		}
		got := c.Apply(n)
		if c.Read() != got.View {
			return fmt.Errorf("read differs from result")
		}
		if _, err = fmt.Println(got.Code, got.View.Session, got.View.Version, got.View.Count, got.View.Need); err != nil {
			return err
		}
	}
}
func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: trace sample.txt")
		os.Exit(2)
	}
	f, err := os.Open(os.Args[1])
	if err == nil {
		err = replay(f)
		if closeErr := f.Close(); err == nil {
			err = closeErr
		}
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
