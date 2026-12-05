<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" alt="JEY CODE datasheet cover: a QFP-24 package outline, part JC-2026-11, die marked JEY CODE, Java-born. Rust-bound. Measured, not claimed." width="100%">
</picture>

## 1 · Features

- **Java-born.** Eighteen of the twenty-seven public repositories here are Java: design patterns, concurrency, XML, reflection, desktop Swing.
- **Rust-bound.** The newest work is inference infrastructure: a slot-based concurrency adapter with TTL reclamation, provider-agnostic semantic retrieval, an OMLX chat CLI.
- **Measured, not claimed.** Every number on this sheet is read from the public GitHub API by a workflow in this repository.
- **No third-party widgets.** Every image is a file in this repository. Nothing here can 503.
- **Open channel.** Java explained in Spanish on YouTube since 2020.
- **One part number.** `JC-2026-11`. No team, no rebranding, no roadmap: one developer and a commit history.

## 2 · General Description

One developer, four eras, one continuous build. This part started on the JVM: public repositories on design patterns, concurrency, XML handling, reflection and desktop Swing, written while learning in public. It then spent two years explaining the same platform on YouTube, in Spanish, with the code published next to every video. In 2026 the work moved to the server, into concurrency control for AI inference providers and provider-agnostic semantic retrieval whose evidence is measured rather than asserted. Nothing on this sheet is a claim you cannot check against the API behind it.

## 3 · Absolute Maximum Ratings

| Symbol | Parameter | Rating |
| --- | --- | --- |
| `TSC` | Time since last commit | 2 days |
| `UNVERIFIED` | Claim published without public evidence | not rated (0) |
| `VENDOR-WIDGET` | Third-party image service inside a published README | not rated (0) |
| `UNTESTED` | Behavior merged without a check that fails first | not rated (0) |
| `FLOATING-PIN` | Decision left to a default | not rated (0) |

**Note 1.** `TSC` is not a specification, it is a quote: *«Programador desde finales de 2019, desde entonces no he pasado más de dos días sin tocar código.»* Ratings are absolute maximums, never recommendations.

## 4 · Electrical Characteristics

| Symbol | Parameter | Value |
| --- | --- | --- |
| `N` | Years shipping code | 7 (since late 2019) |
| `R[PUB]` | Public repositories | 27 |
| `★` | Stars received | 17 |
| `λ` | Primary languages in use | 7 |
| `YT` | Channel live since | 2020 |
| `V[DD]` | Supply | 1 × curiosity |

**Test conditions.** Values read from `https://api.github.com/users/Javi3Code` and its repository list on 2026-12-05: forks excluded, languages counted by primary language. Section 6 is regenerated on a schedule, so this table and those curves can disagree on the day a repository is created — the curves are the live ones.

## 5 · Functional Block Diagram

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blocks-dark.svg">
  <img src="assets/blocks-light.svg" alt="Functional block diagram: U1 JVM and bytecode 2019, U2 teaching in public 2021, U3 tooling for the IDE 2024, U4 inference infrastructure 2026, on one supply rail and tied to ground." width="100%">
</picture>

U1 through U4 are not employers and not job titles: they are the four eras the public repositories actually show. Each stage supplied the next. The JVM practice became teaching material, the teaching material became tooling for the IDE the author lived in, and the tooling became infrastructure for models.

## 6 · Typical Performance Characteristics

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/curves-dark.svg">
  <img src="assets/curves-light.svg" alt="Two generated panels: public repositories created per year, and the cumulative total rising to 27." width="100%">
</picture>

Both panels are generated, not drawn. `.github/workflows/profile.yml` reads the API daily, rewrites `assets/curves-{dark,light}.svg` through `scripts/gen-curves.py`, and commits only when the bytes change. Years with no repository are kept as zero bars on purpose: a gap in the chart is data, not something to hide.

## 7 · Pin Configuration and Function

| Pin | Name | Function |
| --- | --- | --- |
| 1–6 | `JVM` · `BYTECODE` · `JAVA` | The home platform. Eighteen repositories, from design patterns to random-access files. |
| 7–9 | `XML` · `JDBC` · `SWING` | The standard-library era: DOM, SAX and JAXB samples, reflection utilities, Swing effects. |
| 10–11 | `KOTLIN` · `IDE` | Tooling for the workspace: Cathedral, a theme for IntelliJ IDEA. |
| 12–14 | `RUST` · `CONCURRENCY` · `TTL` | Inference plumbing: a slot-based concurrency adapter with time-to-live reclamation. |
| 15–17 | `PYTHON` · `EMBEDDINGS` · `RETRIEVAL` | Provider-agnostic semantic retrieval, ranked with measured evidence. |
| 18–20 | `SHELL` · `LLM` · `REASONING` | An OMLX chat CLI with reasoning control, usage stats and agent config sync. |
| 21 | `YT` | [Jey Code on YouTube](https://www.youtube.com/channel/UC5xqFtQ9o3gNIGABG3s3Yyw) — Java, explained in Spanish. |
| 22 | `GH-A` | [The earlier account](https://github.com/javierpalo), from the Inditex period. Current work lives here, on `@Javi3Code`. |
| 23–24 | `NC` | Reserved. The part is not finished. |

## 8 · Ordering Information

| Repository | Language | Description |
| --- | --- | --- |
| [`omlx_provider`](https://github.com/Javi3Code/omlx_provider) | Shell | What the OMLX CLI does not do: chat with reasoning control, usage stats, config sync. |
| [`jai-inference-rate-limiter-adapter`](https://github.com/Javi3Code/jai-inference-rate-limiter-adapter) | Rust | Concurrency adapter for AI inference providers, slot-based with TTL reclamation. |
| [`smart-retrieval`](https://github.com/Javi3Code/smart-retrieval) | Python | Provider-agnostic semantic retrieval: embeddings, search, ranking, measured evidence. |
| [`JAVA_EXTERNAL_LIBRARIES`](https://github.com/Javi3Code/JAVA_EXTERNAL_LIBRARIES) | Java | Examples using libraries outside the JDK. The most-starred part of the series. |
| [`JAVA_MULTI_THREAD`](https://github.com/Javi3Code/JAVA_MULTI_THREAD) | Java | Multi-threaded Java with basic examples, written for the channel. |
| [`Cathedral_Theme`](https://github.com/Javi3Code/Cathedral_Theme) | Kotlin | Cathedral: a theme for IntelliJ IDEA. |
| [`YTCourse_Java-Functional-Programming`](https://github.com/Javi3Code/YTCourse_Java-Functional-Programming) | Java | The functional-programming course from the channel, published as code. |

All parts ship in the QFP-24 package drawn in section 1. Every row is a live link, not a placeholder.

## 9 · Revision History

| Rev | Date | Change |
| --- | --- | --- |
| 2021.01 | 2021-01 | First public release: JVM practice repositories, from patterns to random-access files. |
| 2021.11 | 2021-11 | Own Maven plugin for file copy, published. |
| 2022.02 | 2022-02 | Functional-programming course published as code. |
| 2023.06 | 2023-06 | Spring samples, dotfiles, Taskfile examples. |
| 2024.12 | 2024-12 | Cathedral: Kotlin tooling for IntelliJ IDEA. |
| 2026.11 | 2026-11 | Inference infrastructure: Rust concurrency adapter, Python retrieval, OMLX CLI. |
| 2026.12 | 2026-12 | This sheet: datasheet format, generated curves, no third-party image service. |

## 10 · Notices

**Data.** Repository count, stars, languages and the curves come from the public GitHub API, read by a workflow in this repository. Private work is not counted and not claimed.

**Replaces.** This sheet replaces the two `github-readme-stats` cards that used to sit here. That project is archived and its public instance answered HTTP 503 while this sheet was being written; the rating above is what that taught.

**Elsewhere.** [YouTube](https://www.youtube.com/channel/UC5xqFtQ9o3gNIGABG3s3Yyw) for the teaching, [the earlier account](https://github.com/javierpalo) for the Inditex period.

**No warranty.** Specifications are subject to change without notice, because the author keeps shipping. Nothing here is a claim of employment, seniority or certification.
