package main

import (
	"container/heap"
	"container/list"
	"sort"
)

type minHeap []int

func (h minHeap) Len() int           { return len(h) }
func (h minHeap) Less(i, j int) bool { return h[i] < h[j] }
func (h minHeap) Swap(i, j int)      { h[i], h[j] = h[j], h[i] }
func (h *minHeap) Push(x any)        { *h = append(*h, x.(int)) }
func (h *minHeap) Pop() any          { old := *h; n := len(old); *h = old[:n-1]; return old[n-1] }

func solve(name string, k int, a []int) []int {
	var result []int
	n := len(a)
	switch name {
	case "window":
		if k <= 0 || k > n {
			return nil
		}
		best, sum := 0, 0
		for i, v := range a {
			sum += v
			if i >= k {
				sum -= a[i-k]
			}
			if i >= k-1 && sum > best {
				best = sum
			}
		}
		return []int{best}
	case "unique":
		seen := make(map[int]bool)
		for _, v := range a {
			if !seen[v] {
				seen[v] = true
				result = append(result, v)
			}
		}
	case "lower":
		lo, hi := 0, n
		for lo < hi {
			mid := lo + (hi-lo)/2
			if a[mid] < k {
				lo = mid + 1
			} else {
				hi = mid
			}
		}
		return []int{lo}
	case "rank":
		for i := range a {
			result = append(result, i)
		}
		sort.Slice(result, func(i, j int) bool {
			x, y := result[i], result[j]
			if a[x] != a[y] {
				return a[x] > a[y]
			}
			return x < y
		})
	case "fifo":
		var in, out []int
		for _, v := range a {
			if v >= 0 {
				in = append(in, v)
				continue
			}
			if len(out) == 0 {
				for len(in) > 0 {
					out = append(out, in[len(in)-1])
					in = in[:len(in)-1]
				}
			}
			if len(out) == 0 {
				result = append(result, -1)
			} else {
				result = append(result, out[len(out)-1])
				out = out[:len(out)-1]
			}
		}
	case "top":
		if k <= 0 {
			return nil
		}
		h := &minHeap{}
		for _, v := range a {
			heap.Push(h, v)
			if h.Len() > k {
				heap.Pop(h)
			}
		}
		result = make([]int, h.Len())
		for i := len(result) - 1; i >= 0; i-- {
			result[i] = heap.Pop(h).(int)
		}
	case "reverse":
		type Node struct {
			v    int
			next *Node
		}
		var head, tail *Node
		for _, x := range a {
			node := &Node{v: x}
			if head == nil {
				head = node
			} else {
				tail.next = node
			}
			tail = node
		}
		var previous *Node
		for head != nil {
			following := head.next
			head.next = previous
			previous = head
			head = following
		}
		for node := previous; node != nil; node = node.next {
			result = append(result, node.v)
		}
	case "lru":
		if k <= 0 {
			return nil
		}
		index := make(map[int]*list.Element)
		recent := list.New()
		for _, v := range a {
			if node := index[v]; node != nil {
				recent.MoveToFront(node)
			} else {
				index[v] = recent.PushFront(v)
				if recent.Len() > k {
					victim := recent.Back()
					delete(index, victim.Value.(int))
					recent.Remove(victim)
				}
			}
		}
		for e := recent.Front(); e != nil; e = e.Next() {
			result = append(result, e.Value.(int))
		}
	case "tree":
		// Only one query: the same answer can be computed directly in a scan.
		last, count := -1, 0
		for _, x := range a {
			if x > k {
				continue
			}
			if x > last {
				last = x
				count = 1
			} else if x == last {
				count++
			}
		}
		if count > 0 {
			return []int{last, count}
		}
	case "hops":
		if k < 1 || n%2 != 0 {
			return []int{-1}
		}
		edges := make([][]int, k)
		for i := 0; i < n; i += 2 {
			x, y := a[i], a[i+1]
			if x < 0 || x >= k || y < 0 || y >= k {
				return []int{-1}
			}
			edges[x] = append(edges[x], y)
		}
		dist := make([]int, k)
		for i := 1; i < k; i++ {
			dist[i] = -1
		}
		queue := []int{0}
		for i := 0; i < len(queue); i++ {
			x := queue[i]
			for _, v := range edges[x] {
				if dist[v] < 0 {
					dist[v] = dist[x] + 1
					queue = append(queue, v)
				}
			}
		}
		return []int{dist[k-1]}
	case "cost":
		if n == 0 {
			return nil
		}
		dp := make([]int, n)
		dp[0] = a[0]
		for i := 1; i < n; i++ {
			prev := dp[i-1]
			if i > 1 && dp[i-2] < prev {
				prev = dp[i-2]
			}
			dp[i] = a[i] + prev
		}
		return []int{dp[n-1]}
	}
	return result
}
