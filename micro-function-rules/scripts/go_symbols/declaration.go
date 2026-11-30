package main

type declaration struct {
	Name        string   `json:"name"`
	Package     string   `json:"package"`
	Receiver    string   `json:"receiver,omitempty"`
	Symbol      string   `json:"symbol"`
	Location    location `json:"location"`
	Lines       int      `json:"lines"`
	FileLines   int      `json:"file_lines"`
	Parameters  int      `json:"parameters"`
	Results     int      `json:"results"`
	Tokens      []string `json:"tokens"`
	UtilitySafe bool     `json:"utility_safe"`
	Version     string   `json:"forwarded_to,omitempty"`
	Doc         string   `json:"doc"`
}
