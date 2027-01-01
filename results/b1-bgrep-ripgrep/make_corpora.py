#!/usr/bin/env python3
"""Write the two deterministic ~50 MB log files of benchmark #1. Usage: make_corpora.py OUTDIR

official.log  byte-for-byte port of cli_gen_log() from anomalyco/blood v0.0.30,
              apps/bdev/bench/cli/corpus.blood (MIT). Blood's published report lists
              50,347,177 bytes and a SHA-256 starting with 5cd8bb32.
ours.log      our own synthetic service log: uneven line lengths, mixed case, some
              non-ASCII text. All names are invented, IPs are from documentation ranges.
"""
import hashlib
import pathlib
import random
import sys

WORDS = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa",
         "lambda", "mu"]


def official() -> bytes:
    s1, s2, out = 7, 11, []
    for i in range(500_000):
        s1 = (s1 * 251 + 11) % 32749
        s2 = (s2 * 241 + 7) % 32719
        r = s1 * 32719 + s2
        level = {0: "ERROR", 1: "WARN", 2: "DEBUG"}.get(r % 20, "INFO")
        needle = " NEEDLE_A" if i % 997 == 0 else ""
        out.append(f"2026-12-10T12:{i // 60 % 60:02d}:{i % 60:02d}Z level={level} svc=svc-{r % 32:02d} "
                   f"host=node-{r % 128:03d} req={i:07d} ms={r % 900 + 1:03d} trace={r:08x} "
                   f"msg={WORDS[r % 12]}{needle}\n")
    return "".join(out).encode()


SERVICES = ["checkout", "search-api", "auth", "image-resizer", "mailer", "inventory", "billing"]
PATHS = ["/", "/login", "/cart", "/api/v2/items", "/api/v2/orders/export", "/static/app.js", "/città/torino"]
NOTES = ["ok", "cache hit", "cache miss, fetched from origin", "retrying after backoff",
         "user agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko)",
         "résumé uploaded", "slow query on table order_items using index order_items_created_at"]
TIMEOUTS = ["timeout", "Timeout", "TIMEOUT"]


def ours(size: int = 50_000_000) -> bytes:
    rnd = random.Random(20270105).random   # random() is stable across Python versions
    out, total, i = [], 0, 0
    while total < size:
        p = rnd()
        status = 200 if p < 0.90 else 404 if p < 0.96 else 302 if p < 0.98 else 500 + int(rnd() * 4)
        level = "ERROR" if status >= 500 else "WARN" if status == 404 else "INFO"
        duration = int(5 + 4000 * rnd() ** 6)
        note = NOTES[int(rnd() * len(NOTES))]
        if rnd() < 0.01:
            note += f"; upstream {TIMEOUTS[int(rnd() * 3)]}"
        if rnd() < 0.0005:
            note += "; order flagged by fraud-review"
        line = (f"[{i // 3600000 % 24:02d}:{i // 60000 % 60:02d}:{i // 1000 % 60:02d}.{i % 1000:03d}] {level} "
                f"{SERVICES[int(rnd() * len(SERVICES))]} 192.0.2.{int(rnd() * 256)} "
                f"GET {PATHS[int(rnd() * len(PATHS))]} status={status} duration={duration}ms {note}\n").encode()
        out.append(line)
        total += len(line)
        i += 1 + int(rnd() * 200)
    return b"".join(out)


def main() -> None:
    outdir = pathlib.Path(sys.argv[1])
    for name, data in (("official.log", official()), ("ours.log", ours())):
        digest = hashlib.sha256(data).hexdigest()
        if name == "official.log" and not (len(data) == 50_347_177 and digest.startswith("5cd8bb32")):
            sys.exit(f"official.log differs from Blood's corpus: {len(data)} bytes, {digest}")
        (outdir / name).write_bytes(data)
        print(f"{name}: {len(data)} bytes, {data.count(10)} lines, sha256 {digest}")


if __name__ == "__main__":
    main()
