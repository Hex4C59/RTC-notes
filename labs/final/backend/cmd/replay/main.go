package main

import (
	"example.org/finalroom"
	"fmt"
	"io"
	"os"
)

func run(r io.Reader, w io.Writer) error {
	limit := finalroom.New(2)
	for {
		var command finalroom.Request
		n, err := fmt.Fscan(r, &command.At, &command.Room, &command.User, &command.ID, &command.Target)
		if err == io.EOF && n == 0 {
			return nil
		}
		if err != nil {
			return fmt.Errorf("incomplete row: %v", err)
		}
		result := limit.Admit(command)
		rooms, recent, receipts := limit.Counts()
		if _, err = fmt.Fprintf(w, "%d %s %s %s replay=%t rooms=%d accepted=%d receipts=%d\n", command.At, command.Room, command.ID, result.Code, result.Replay, rooms, recent, receipts); err != nil {
			return err
		}
	}
}
func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: replay sample.txt")
		os.Exit(2)
	}
	f, err := os.Open(os.Args[1])
	if err == nil {
		err = run(f, os.Stdout)
		if closing := f.Close(); err == nil {
			err = closing
		}
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
