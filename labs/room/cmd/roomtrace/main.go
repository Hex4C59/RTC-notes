// Each input line is one event in a deterministic local test, not a network login.
package main

import (
	"bufio"
	"context"
	"encoding/json"
	c "example.org/roomlab/contract"
	"fmt"
	"io"
	"os"
	"time"
)

type input struct {
	c.Command
	Fault   string `json:"fault"`
	Inspect string `json:"inspect"`
}
type output struct {
	Step    int     `json:"step"`
	ID      string  `json:"id"`
	User    string  `json:"user"`
	Result  c.Reply `json:"result"`
	Current c.View  `json:"current"`
	Changes int     `json:"changes"`
}

func run(reader io.Reader, writer io.Writer) error {
	e := c.NewEnv()
	srv := newService(e)
	defer func() { srv.Close() }()
	scanner := bufio.NewScanner(reader)
	enc := json.NewEncoder(writer)
	step := 0
	for scanner.Scan() {
		step++
		var cmd input
		if err := json.Unmarshal(scanner.Bytes(), &cmd); err != nil {
			return fmt.Errorf("line %d: %w", step, err)
		}
		if cmd.Inspect == "" {
			cmd.Inspect = "a"
		}
		switch cmd.Fault {
		case "":
		case "gate_down":
			e.Media.Down.Store(true)
		case "gate_up":
			e.Media.Down.Store(false)
		case "ack_lost":
			e.Media.LoseAck.Store(true)
		case "reply_lost":
			e.Lost.Store(true)
		case "cache_down":
			e.CacheDown.Store(true)
		case "cache_up":
			e.CacheDown.Store(false)
		case "restart":
			srv.Close()
			srv = newService(e)
		default:
			return fmt.Errorf("unknown fault on line %d", step)
		}
		reply := c.Reply{Code: "observe"}
		if cmd.Action != "" {
			ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
			result, err := srv.Do(ctx, cmd.Command)
			cancel()
			reply = result
			if err != nil {
				if err == c.ErrLost {
					reply.Code = "reply_lost"
				} else {
					return err
				}
			}
		}
		if err := enc.Encode(output{step, cmd.ID, cmd.Inspect, reply, e.Inspect(cmd.Inspect), e.Media.Changes()}); err != nil {
			return err
		}
	}
	if err := scanner.Err(); err != nil {
		return err
	}
	srv.Close()
	if e.Workers.Load() != 0 {
		return fmt.Errorf("workers still active")
	}
	return nil
}
func main() {
	var stream io.Reader = os.Stdin
	if len(os.Args) == 2 {
		f, err := os.Open(os.Args[1])
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		defer f.Close()
		stream = f
	}
	if err := run(stream, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
