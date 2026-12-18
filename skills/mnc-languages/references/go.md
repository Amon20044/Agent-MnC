# Go

**Official docs:** https://go.dev/doc/ · standard library: https://pkg.go.dev/std · Effective Go: https://go.dev/doc/effective_go
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Modules | `go mod tidy`, `go.sum` committed | |
| Format | `gofmt` (or `goimports`) | not optional |
| Lint | `go vet`, golangci-lint | |
| Tests | `go test ./... -race` | table-driven tests |
| Docs | doc comments, shown on pkg.go.dev | |

**Doc comments:** a comment starting with the symbol's name right above each exported symbol: `// Parse reads ...`.

**Idioms:** return errors, wrap with `fmt.Errorf("...: %w", err)`, check with `errors.Is`/`errors.As`; accept interfaces, return structs; small interfaces defined by the consumer; `context.Context` as the first parameter for anything that blocks; the standard library first (`net/http`, `log/slog`).

**Mistakes models make:** ignoring errors with `_`; goroutines that never end; sharing maps across goroutines without a lock; `panic` for normal errors; Java-style getters and deep package trees.
