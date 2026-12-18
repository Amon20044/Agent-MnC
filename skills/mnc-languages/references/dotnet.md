# C# and .NET

**Official docs:** https://learn.microsoft.com/dotnet/ · C#: https://learn.microsoft.com/dotnet/csharp/
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Build and packages | `dotnet` CLI, NuGet; central package management for many projects | |
| Format | `dotnet format` with an `.editorconfig` | |
| Lint | Roslyn analyzers, `<Nullable>enable</Nullable>`, warnings as errors in CI | |
| Tests | xUnit or NUnit or MSTest, whichever the repo uses | |
| Docs | XML doc comments, DocFX | |

**Doc comments:** `/// <summary>...</summary> <param name="x">...</param> <returns>...</returns> <exception cref="...">`.

**Idioms:** async all the way with `CancellationToken`; dependency injection from `Microsoft.Extensions`; records for data; nullable reference types on; `ILogger<T>`.

**Mistakes models make:** `.Result` or `.Wait()` on tasks (deadlocks); `async void` outside event handlers; old .NET Framework APIs in modern .NET; `HttpClient` created per request instead of `IHttpClientFactory`.
