//go:build practice

package checkview

type attempt struct{}

func New() Cache                         { return &attempt{} }
func (a *attempt) Apply(n Notice) Result { return Result{Code: "todo"} }
func (a *attempt) Read() View            { return View{Need: 1} }
