# Go SDK

Go 1.22+, no runtime dependencies.

```bash
go get github.com/keenableai/keenable-sdk/go@v0.1.1
```

```go
package main

import (
	"context"
	"fmt"
	"log"

	"github.com/keenableai/keenable-sdk/go"
)

func main() {
	client, err := keenable.New(nil) // reads KEENABLE_API_KEY; keyless if unset
	if err != nil {
		log.Fatal(err)
	}
	defer client.Close()

	snippet := 400
	results, err := client.Search(context.Background(), "post-training quantization LLM",
		&keenable.SearchOptions{
			Site:             "arxiv.org",
			PublishedAfter:   "2026-01-01",
			MaxResults:       5,
			SnippetMaxLength: &snippet,
		})
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(results.ToContext(nil))

	page, err := client.Fetch(context.Background(), "https://arxiv.org/abs/2611.00286")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(page.Title)
}
```

Options (`*keenable.Options`): `APIKey` (pointer), `BaseURL` (pointer), `Timeout` (default 30s), `ClientSource`.

Tool calling: pass `keenable.Tools` (or `SearchTool` / `FetchTool`) to the model, then run each call with
`keenable.RunToolCall(ctx, client, name, arguments) (string, error)`. `arguments` is the raw JSON string or a map.

Errors: `RateLimitError`, `AuthError`, `APIError` (check `StatusCode == 402` for out of credits),
`ConnectionError`, `InvalidRequestError`. All implement `keenable.Error`. Use `errors.As` to branch.
