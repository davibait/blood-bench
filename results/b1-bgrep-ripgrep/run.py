#!/usr/bin/env python3
"""Benchmark #1: bgrep (Blood) vs ripgrep (Rust), single thread.

Usage: run.py WORKDIR [--out DIR] [--check-only]

For each search: compare exit code and SHA-256 of the output of every program first. If they
differ, the search is reported as invalid and is not timed. Otherwise time it with hyperfine:
3 rounds of 10 runs per program, rotating the order, so no program always goes first.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import platform
import shlex
import statistics
import subprocess
import sys

PROGRAMS = ["bgrep", "rg-14.1.1", "rg-16.0.0"]
SEARCHES = [  # (corpus, id, arguments) -- fixed before the first measurement
    ("official.log", "word", ["NEEDLE_A"]),
    ("official.log", "regex", ["svc-(0[0-9]|1[0-5]).*ms=[89][0-9]{2}"]),  # source of the 2.37x claim
    ("official.log", "ignore-case", ["-i", "error"]),
    ("official.log", "count", ["-c", "ERROR"]),
    ("official.log", "absent", ["NOT_IN_THIS_FILE"]),
    ("ours.log", "word", ["fraud-review"]),
    ("ours.log", "regex", ["status=50[0-9] duration=[0-9]{4}ms"]),
    ("ours.log", "ignore-case", ["-i", "timeout"]),
    ("ours.log", "count", ["-c", "ERROR"]),
    ("ours.log", "absent", ["NOT_IN_THIS_FILE"]),
]
ROUNDS, RUNS, WARMUP, CORE = 3, 10, 3, "2"
ENV = {**os.environ, "BGREP_NO_CACHE": "1", "LC_ALL": "C.UTF-8"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def first_line(path: str) -> str:
    try:
        return pathlib.Path(path).read_text().splitlines()[0]
    except OSError:
        return "unknown"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path)
    ap.add_argument("--check-only", action="store_true", help="compare outputs, measure nothing")
    args = ap.parse_args()
    if not args.check_only and not args.out:
        ap.error("--out is required when measuring")
    work = args.workdir.resolve()
    load = os.getloadavg()[0]
    if not args.check_only and load > 1.0:
        sys.exit(f"machine is busy (load {load:.2f}): close other programs and retry")

    cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    report = {
        "benchmark": "b1-bgrep-ripgrep",
        "date": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "environment": {
            "cpu": cpu, "kernel": platform.release(), "load_1m": load, "pinned_core": CORE,
            "governor": first_line(f"/sys/devices/system/cpu/cpu{CORE}/cpufreq/scaling_governor"),
            "hyperfine": subprocess.check_output(["hyperfine", "--version"], text=True).strip(),
        },
        "programs": {p: {
            "version": subprocess.check_output([work / "bin" / p, "--version"], text=True).splitlines()[0],
            "sha256": sha256((work / "bin" / p).read_bytes())} for p in PROGRAMS},
        "corpora": {c: sha256((work / "corpus" / c).read_bytes()) for c in ("official.log", "ours.log")},
        "searches": [],
    }
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)   # never overwrite earlier results

    for corpus, name, extra in SEARCHES:
        tail = ["--no-config", "-j1", *extra, str(work / "corpus" / corpus)]
        entry = {"corpus": corpus, "search": name, "arguments": tail[:-1], "outputs": {}}
        for p in PROGRAMS:
            r = subprocess.run([work / "bin" / p, *tail], stdin=subprocess.DEVNULL,
                               capture_output=True, env=ENV)
            entry["outputs"][p] = {"exit": r.returncode, "bytes": len(r.stdout),
                                   "lines": r.stdout.count(b"\n"), "sha256": sha256(r.stdout)}
        first = entry["outputs"][PROGRAMS[0]]
        entry["valid"] = (all(o == first for o in entry["outputs"].values())
                          and first["exit"] == (1 if name == "absent" else 0))
        report["searches"].append(entry)
        print(f"{corpus:13} {name:12} {'same output' if entry['valid'] else 'INVALID: outputs differ'}"
              f"  exit={first['exit']} lines={first['lines']}", flush=True)
        if args.check_only or not entry["valid"]:
            continue

        times = {p: [] for p in PROGRAMS}
        for i in range(ROUNDS):
            order = PROGRAMS[i:] + PROGRAMS[:i]
            raw = args.out / f"{corpus.removesuffix('.log')}-{name}-round{i + 1}.json"
            cmd = ["hyperfine", "-N", "--style", "none", "--output", "pipe", "--warmup", str(WARMUP),
                   "--runs", str(RUNS), "--export-json", str(raw)]
            if name == "absent":
                cmd.append("--ignore-failure")   # exit code 1 means "no match"
            for p in order:
                cmd += ["-n", p, shlex.join(["taskset", "-c", CORE, str(work / "bin" / p), *tail])]
            subprocess.run(cmd, check=True, env=ENV, stdout=subprocess.DEVNULL)
            text = raw.read_text().replace(str(work), "WORKDIR")   # no local paths in published data
            raw.write_text(text)
            for res in json.loads(text)["results"]:
                times[res["command"]] += [t * 1000 for t in res["times"]]
        entry["ms"] = {p: {"median": round(statistics.median(t), 3), "min": round(min(t), 3),
                           "max": round(max(t), 3), "runs": len(t)} for p, t in times.items()}
        base = entry["ms"]["bgrep"]["median"]
        entry["rg_time_over_bgrep_time"] = {p: round(entry["ms"][p]["median"] / base, 2) for p in PROGRAMS[1:]}
        print("   ", {p: m["median"] for p, m in entry["ms"].items()}, entry["rg_time_over_bgrep_time"], flush=True)

    if args.out:
        (args.out / "results.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
