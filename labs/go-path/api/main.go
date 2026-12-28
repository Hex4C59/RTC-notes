package main

import (
	"errors"
	"fmt"
)

var ErrClosed = errors.New("room closed")

type Checker interface{ Allowed(string) error }
type Gate struct{ Closed bool }

func (g Gate) Allowed(user string) error {
	if g.Closed {
		return ErrClosed
	}
	if user == "" {
		return errors.New("empty user")
	}
	return nil
}
func enter(c Checker, user string) error {
	defer fmt.Println("finish", user)
	if err := c.Allowed(user); err != nil {
		return fmt.Errorf("join %s: %w", user, err)
	}
	return nil
}

type JoinError struct{}

func (*JoinError) Error() string { return "join failed" }
func main() {
	err := enter(Gate{Closed: true}, "a")
	fmt.Println("closed", errors.Is(err, ErrClosed))
	fmt.Println("allowed", enter(Gate{}, "b") == nil)
	var typed *JoinError
	var boxed error = typed
	fmt.Println("nil", typed == nil, boxed == nil)
}
