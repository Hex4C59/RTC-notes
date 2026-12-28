package main

import "fmt"

type Room struct {
	Name    string
	Members []string
	Muted   map[string]bool
}

func (r *Room) Join(user string) bool {
	if user == "" {
		return false
	}
	if r.Muted == nil {
		r.Muted = make(map[string]bool)
	}
	if _, exists := r.Muted[user]; exists {
		return false
	}
	r.Members = append(r.Members, user)
	r.Muted[user] = false
	return true
}

func (r Room) Snapshot() []string {
	copyOfMembers := make([]string, len(r.Members))
	copy(copyOfMembers, r.Members)
	return copyOfMembers
}

func main() {
	var room Room
	room.Name = "r8"
	fmt.Println(room.Join("a"), room.Join("a"))
	room.Join("b")
	snapshot := room.Snapshot()
	borrowed := room.Members[:1]
	borrowed[0] = "edited"
	fmt.Println("shared", room.Members, "snapshot", snapshot)

	base := []int{7, 8, 9}
	short := base[:1]
	extended := append(short, 10)
	fmt.Println(len(short), cap(short), extended, base)
	isolated := append(base[:1:1], 11)
	fmt.Println(isolated, base)
	value, ok := room.Muted["missing"]
	fmt.Println("missing", value, ok)
	value, ok = room.Muted["a"]
	fmt.Println("member", value, ok)
}
