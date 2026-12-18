# Swift

**Official docs:** https://www.swift.org/documentation/ · Apple: https://developer.apple.com/documentation/
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Packages | Swift Package Manager | |
| Format | swift-format | |
| Lint | SwiftLint | |
| Tests | Swift Testing (`@Test`) or XCTest, as the repo uses | |
| Docs | DocC | |

**Doc comments:** `///` with a summary, `- Parameters:`, `- Returns:`, `- Throws:`.

**Idioms:** value types (structs, enums) first; `async`/`await` and actors for concurrency; `guard` for early exit; protocols with extensions; SwiftUI with the Observation framework in new UI code.

**Mistakes models make:** force unwrap `!`; completion handlers where async exists; updating UI off the main actor; old `ObservableObject` patterns in projects that use `@Observable`.
