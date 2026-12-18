# Java and Kotlin

**Official docs:** Java: https://docs.oracle.com/en/java/ · Kotlin: https://kotlinlang.org/docs/home.html
**llms.txt:** https://kotlinlang.org/llms.txt was live when checked on 18 Dec 2026. Java: Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Build | the repo's Gradle (Kotlin DSL) or Maven; use the wrapper (`./gradlew`, `./mvnw`) | |
| Format | Kotlin: ktlint or ktfmt; Java: google-java-format or Spotless | |
| Lint | Kotlin: detekt; Java: Error Prone or SpotBugs | |
| Tests | JUnit 5; Kotest or MockK for Kotlin | |
| Docs | Javadoc; KDoc with Dokka | |

**Doc comments:** `/** Summary. @param x ... @return ... @throws ... */`. KDoc uses the same shape with Markdown.

**Idioms (Java):** records for data; `Optional` for return values, not fields; try-with-resources; streams where they read better than loops; `java.time`. **Kotlin:** `val` by default; data classes; null safety instead of `!!`; coroutines with structured concurrency.

**Mistakes models make:** `java.util.Date`; catching `Exception` and ignoring it; Kotlin `!!`; `GlobalScope`; mixing Java-style getters into Kotlin.
