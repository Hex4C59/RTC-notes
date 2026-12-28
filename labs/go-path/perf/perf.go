package perf

// Remove duplicate viewer numbers. Preserve the order of the first appearance.
func Scan(ids []int) []int {
	result := make([]int, 0, len(ids))
	for _, id := range ids {
		found := false
		for _, old := range result {
			if id == old {
				found = true
				break
			}
		}
		if !found {
			result = append(result, id)
		}
	}
	return result
}
func Index(ids []int) []int {
	seen := make(map[int]struct{}, len(ids))
	result := make([]int, 0, len(ids))
	for _, id := range ids {
		if _, ok := seen[id]; ok {
			continue
		}
		seen[id] = struct{}{}
		result = append(result, id)
	}
	return result
}
