//go:build !practice

package feed

func (c *Client) Apply(stream int, m Message) string {
	if c.stream <= 0 || stream != c.stream || m.Session != c.session || m.Room != "r8" {
		return "stale"
	}
	snapshot := m.Kind == "snapshot"
	if m.Version < 1 || (!snapshot && m.Kind != "patch") ||
		(snapshot && (m.Watch == nil || m.Publish == nil)) ||
		(!snapshot && m.Watch == nil && m.Publish == nil) {
		return "invalid"
	}
	if m.Version < c.high || (c.view.Known && m.Version == c.high) {
		return "duplicate"
	}
	if !snapshot && (!c.view.Known || m.Version != c.view.Version+1) {
		c.high = m.Version
		c.view = State{}
		return "need-snapshot"
	}
	c.high = m.Version
	c.view.Version = m.Version
	if m.Watch != nil {
		c.view.Watch = *m.Watch
	}
	if m.Publish != nil {
		c.view.Publish = *m.Publish
	}
	c.view.Known = true
	if snapshot {
		return "synced"
	}
	return "applied"
}
