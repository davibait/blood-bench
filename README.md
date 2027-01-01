# Blood Bench

Open, reproducible benchmarks of the **Blood** programming language (Anomaly / OpenCode)
against Rust and TypeScript, built and run by AI coding agents.

This repository is the evidence layer behind the *Bleeding Edge* newsletter.
Every number we publish in the newsletter links to a run in `results/` that anyone can reproduce.

## Why open

Claims about a new language are cheap. We publish the protocol first, the data second,
and we report failures as failures.

## Contents

- [`PROTOCOL.md`](PROTOCOL.md) — benchmark protocol v1: tasks, metrics, methodology, rules.
- `results/` — one folder per benchmark: `TEMPLATE.json` schema, raw agent logs, result JSON.
- [`scripts/collect_news.py`](scripts/collect_news.py) — weekly news collector (stdlib only, no API keys needed).
- `.github/workflows/collect.yml` — runs the collector every Monday and commits the digest.

## How to reproduce a benchmark

1. Read `PROTOCOL.md` for the task spec and acceptance criteria.
2. Pin the versions listed in the result JSON you want to reproduce.
3. Run the same prompt with your agent, N=3 seeds, on comparable hardware.
4. Compare with the published run; open an issue if numbers diverge.

## Transparency

- Content is AI-produced, human-reviewed before publishing.
- Benchmarks are run by agents; prompts, seeds and raw logs are committed.
- No result is ever published without its raw data.

## License

MIT
