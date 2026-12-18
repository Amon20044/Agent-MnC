# Rust

**Official docs:** https://doc.rust-lang.org/book/ · standard library: https://doc.rust-lang.org/std/ · crates: https://docs.rs/
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Build and packages | Cargo, `Cargo.lock` committed for binaries | |
| Format | `cargo fmt` | |
| Lint | `cargo clippy -- -D warnings` | |
| Tests | `cargo test`; doc tests run too | |
| Errors | `thiserror` in libraries, `anyhow` in apps | |
| Serialization | serde | |
| Docs | `///` doc comments, `cargo doc` | |

**Doc comments:** `///` with a summary line, `# Examples` (it runs as a test), `# Errors` and `# Panics` sections.

**Idioms:** `Result` and `?`; borrow instead of clone; enums for states; iterators over index loops; one async runtime (usually tokio).

**Mistakes models make:** `.unwrap()` outside tests; cloning to silence the borrow checker; blocking calls inside async code; outdated crate APIs (check docs.rs for the pinned version).
