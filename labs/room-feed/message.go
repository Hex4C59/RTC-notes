package feed

// An omitted field means "unchanged" in a patch. An explicit false is a change.
type Message struct {
	Room    string `json:"room"`
	Session int    `json:"session"`
	Version int    `json:"version"`
	Kind    string `json:"kind"`
	Watch   *bool  `json:"watch,omitempty"`
	Publish *bool  `json:"publish,omitempty"`
}

type State struct {
	Known   bool
	Version int
	Watch   bool
	Publish bool
}

// The application chooses a new stream and session when it opens a connection.
// These identities are kept locally, not trusted from arbitrary updates.
type Client struct {
	stream  int
	session int
	high    int
	view    State
}

func (c *Client) Begin(stream, session int) {
	if stream <= c.stream || session <= 0 {
		return
	}
	if session != c.session {
		c.high = 0
	}
	c.stream = stream
	c.session = session
	c.view = State{}
}

func (c *Client) Current() State { return c.view }
