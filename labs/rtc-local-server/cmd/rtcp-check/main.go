// Independently parse the Python exercise with the pinned Pion RTCP dependency.
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"reflect"

	"github.com/pion/rtcp"
)

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: go run ./cmd/rtcp-check REPORT_DIRECTORY")
		os.Exit(2)
	}
	expected := map[string][]rtcp.Packet{
		"sr-compound.bin": {&rtcp.SenderReport{}, &rtcp.SourceDescription{}},
		"rr-compound.bin": {&rtcp.ReceiverReport{}, &rtcp.SourceDescription{}},
		"nack.bin":        {&rtcp.TransportLayerNack{}},
		"pli.bin":         {&rtcp.PictureLossIndication{}},
	}
	results := map[string]any{}
	for name, types := range expected {
		data, err := os.ReadFile(filepath.Join(os.Args[1], name))
		if err != nil {
			panic(err)
		}
		packets, err := rtcp.Unmarshal(data)
		if err != nil {
			panic(err)
		}
		if len(packets) != len(types) {
			panic("unexpected packet count")
		}
		for i := range packets {
			if reflect.TypeOf(packets[i]) != reflect.TypeOf(types[i]) {
				panic("unexpected packet type")
			}
		}
		encoded, err := rtcp.Marshal(packets)
		if err != nil {
			panic(err)
		}
		if !bytes.Equal(data, encoded) {
			panic("independent parser round trip differs")
		}
		results[name] = map[string]any{"bytes": len(data), "packets": packets, "round_trip_equal": true}
	}
	data, err := os.ReadFile(filepath.Join(os.Args[1], "rr-compound.bin"))
	if err != nil {
		panic(err)
	}
	badVersion := append([]byte(nil), data...)
	badVersion[0] = 0x41
	badLength := append([]byte(nil), data...)
	badLength[2], badLength[3] = 0xff, 0xff
	for _, bad := range [][]byte{data[:len(data)-1], badVersion, badLength} {
		if _, err := rtcp.Unmarshal(bad); err == nil {
			panic("independent parser accepted invalid data")
		}
	}
	results["invalid_inputs_rejected"] = 3
	output, err := json.MarshalIndent(results, "", "  ")
	if err != nil {
		panic(err)
	}
	fmt.Println(string(output))
}
