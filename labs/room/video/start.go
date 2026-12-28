//go:build practice

package video

import "example.org/roomlab/contract"

type Policy struct{}

func (p *Policy) Update(now int64, current contract.View, req *Request) Reply {
	return Reply{Code: "todo"}
}
