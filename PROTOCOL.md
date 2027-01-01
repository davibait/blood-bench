# Benchmark Protocol v1

> **Update, 2027-01-01:** the agent benchmarks below (T1–T3) are postponed until we have a safe,
> isolated environment to run them in. Benchmark #1 compares two existing programs instead, bgrep
> and ripgrep. Its rules are fixed in the scripts in
> [`results/b1-bgrep-ripgrep/`](results/b1-bgrep-ripgrep/).

Status: **frozen on 2026-12-31**. Any change to tasks, metrics or rules bumps the version
and is recorded at the bottom. Results are only comparable within one protocol version.

## Principles

1. **Same everything, except the language.** Same model, same agent, same prompt, same
   machine, same acceptance criteria. Only the implementation language differs.
2. **N = 3 seeds.** Each task is run 3 times per language with different seeds. We report
   the median; raw runs are always attached.
3. **Failures are data.** If an agent cannot produce a passing build in Blood, that *is*
   the result. No rerun-until-pretty.
4. **Pre-registration.** Acceptance criteria are written *before* the first run and never
   edited afterwards.

## Metrics

| Metric | Definition |
|---|---|
| `time_to_green_s` | Seconds from agent start to first build passing all acceptance tests |
| `iterations` | Number of agent tool/fix cycles until green |
| `loc` | Lines of non-test source produced |
| `defects` | Failures found by the shared post-hoc differential test suite |
| `perf` | Task-specific runtime numbers (see tasks), median of 5 process runs |

Environment block recorded for every run: language version, compiler/toolchain version,
model, agent, agent config, date, machine spec.

## Tasks

### T1 — Log search CLI
Build a grep-like tool over a 50 MB structured log corpus: fixed-string and regex modes,
count/first-match modes, streaming stdin. Acceptance: 40 differential tests against
`ripgrep` output (committed to `results/t1-logsearch/tests/` before the first run). Perf: wall time on the corpus,
fixed regex set.

### T2 — JSON query tool
Implement a 10-operation subset of `jq` (field access, iteration, select, map, sort,
aggregate). Acceptance: 60 differential tests against `jq` 1.7 on a 15 MB JSON file.
Perf: wall time for a fixed query set.

### T3 — Wasm browser module
Boids flocking simulation (N=2000 agents, 60 FPS target) compiled to WebAssembly.
Acceptance: loads and animates in Chrome + Firefox. Perf: FPS at fixed agent count,
gzipped bundle size.

## Prompt template

One prompt per task, stored verbatim in `results/<task>/prompt.txt`, identical across
languages except for the language name. No follow-up hints beyond "make the tests pass".

## Reporting rules

- Every published number links to a `results/<task>/<date>/` folder containing the result
  JSON, raw agent logs and the exact prompt.
- We never publish a single cherry-picked run; medians only, all runs attached.
- Third-party claims (e.g. official Blood benchmarks) are quoted with source and, where
  possible, re-tested under this protocol before being repeated.

## Changelog

- v1 (2026-12-31): initial protocol, tasks T1–T3.
- v1, clarification (2027-01-01): T1 tests are not written yet; the text now says they will be
  committed before the first run, and the folder path matches `results/README.md`. Tasks,
  metrics and rules are unchanged, so the version stays v1.
- v1, note (2027-01-01): T1–T3 postponed until a safe, isolated environment is ready. Benchmark #1
  (bgrep vs ripgrep) runs outside this protocol. Tasks, metrics and rules are unchanged.
