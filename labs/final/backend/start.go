//go:build practice

package finalroom

type trial struct{}

func New(limit int) Service               { return &trial{} }
func (s *trial) Admit(r Request) Decision { return Decision{Code: "todo"} }
func (s *trial) Counts() (int, int, int)  { return 0, 0, 0 }
