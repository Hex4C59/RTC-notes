// Package student is the exercise starting point. Keep the exported contract.
package student

import (
	"context"
	"example.org/roomlab/contract"
)

type room struct{ env *contract.Env }

func New(env *contract.Env) contract.Service { return &room{env: env} }
func (r *room) Do(ctx context.Context, c contract.Command) (contract.Reply, error) {
	if err := ctx.Err(); err != nil {
		return contract.Reply{}, err
	}
	return contract.Reply{Code: "todo"}, nil
}
func (r *room) Close() {}
