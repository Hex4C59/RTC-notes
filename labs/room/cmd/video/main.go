// CLI adapter for a deterministic local room. All identities are test data.
package main

import (
	"bufio"
	"context"
	"encoding/json"
	"example.org/roomlab/contract"
	"example.org/roomlab/video"
	"fmt"
	"io"
	"os"
	"time"
)

type event struct {
	At    *int64            `json:"at"`
	Room  *contract.Command `json:"room"`
	Video *video.Request    `json:"video"`
}

type line struct {
	Step    int         `json:"step"`
	At      int64       `json:"at_ms"`
	Result  string      `json:"room_result"`
	Session int         `json:"session"`
	Grant   int         `json:"grant"`
	Voice   bool        `json:"voice"`
	Watch   bool        `json:"watch"`
	Video   video.Reply `json:"video"`
}

func run(reader io.Reader, writer io.Writer) error {
	env := contract.NewEnv()
	room := newRoom(env)
	defer room.Close()
	var policy video.Policy
	input := bufio.NewScanner(reader)
	output := json.NewEncoder(writer)
	i := 0
	var last int64
	for input.Scan() {
		i++
		var e event
		if err := json.Unmarshal(input.Bytes(), &e); err != nil {
			return err
		}
		if e.At == nil || *e.At < last || *e.At > 86400000 || (e.Room != nil && e.Video != nil) {
			return fmt.Errorf("bad teaching event at line %d", i)
		}
		last = *e.At
		result := "observe"
		if e.Room != nil {
			ctx, finish := context.WithTimeout(context.Background(), 2*time.Second)
			got, err := room.Do(ctx, *e.Room)
			finish()
			if err != nil {
				return err
			}
			result = got.Code
		}
		view := env.Inspect("a")
		reply := policy.Update(last, view, e.Video)
		if err := output.Encode(line{i, last, result, view.Session, view.Grant, view.Publish, view.Watch, reply}); err != nil {
			return err
		}
	}
	if i == 0 {
		return fmt.Errorf("empty input")
	}
	return input.Err()
}

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: video cases/restrict.jsonl")
		os.Exit(2)
	}
	file, err := os.Open(os.Args[1])
	if err == nil {
		err = run(file, os.Stdout)
		if closeErr := file.Close(); err == nil {
			err = closeErr
		}
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
