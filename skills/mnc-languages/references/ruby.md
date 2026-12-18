# Ruby

**Official docs:** https://www.ruby-lang.org/en/documentation/ · Rails guides: https://guides.rubyonrails.org/
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Packages | Bundler, `Gemfile.lock` committed for apps | |
| Format and lint | RuboCop (or Standard) | |
| Tests | RSpec or Minitest, as the repo uses | |
| Types (optional) | RBS with Steep, or Sorbet | |
| Docs | YARD | |

**Doc comments:** YARD tags: `# @param name [Type] meaning`, `# @return [Type]`, `# @raise [Error]`.

**Idioms:** small methods; blocks and `Enumerable`; keyword arguments; Rails conventions over configuration.

**Mistakes models make:** N+1 queries in Rails (use `includes`); monkey-patching core classes; callbacks doing business logic; old Rails syntax for the pinned version.
