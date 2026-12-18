# Dart and Flutter

**Official docs:** https://dart.dev/guides · https://docs.flutter.dev/
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Packages | `dart pub` / `flutter pub`, `pubspec.lock` committed for apps | |
| Format | `dart format` | |
| Lint | `dart analyze` with `flutter_lints` or `lints` | |
| Tests | `flutter test` (widget tests), `integration_test` | |
| Docs | `///` doc comments, `dart doc` | |

**Doc comments:** `///` starting with a one-sentence summary; reference names in [brackets].

**Idioms:** sound null safety; `const` constructors; small widgets; one state approach used across the app (the repo's choice).

**Mistakes models make:** `setState` after `dispose`; using `BuildContext` across async gaps; heavy work in `build`; deprecated widgets and APIs from old Flutter versions.
