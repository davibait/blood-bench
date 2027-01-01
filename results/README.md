# Results

One folder per benchmark, named `<task>/<ISO date>/`:

```
results/
  t1-logsearch/
    tests/            # shared differential tests (committed once, never edited per-run)
    prompt.txt        # verbatim prompt, one per language
    2027-01-05/
      results.json    # schema below
      blood.run1.log  # raw agent logs
      rust.run1.log
```

## `results.json` schema

```json
{
  "protocol_version": "v1",
  "task": "t1-logsearch",
  "date": "2027-01-05",
  "environment": {
    "blood": "0.x.y",
    "rust": "1.z.w",
    "model": "",
    "agent": "",
    "machine": ""
  },
  "runs": [
    {
      "seed": 1,
      "language": "blood",
      "time_to_green_s": 0,
      "iterations": 0,
      "loc": 0,
      "defects": 0,
      "perf": {"metric": "wall_ms_corpus", "value": 0}
    }
  ],
  "median": {"blood": {}, "rust": {}},
  "notes": "anything the reader should know, including failures"
}
```

Copy `TEMPLATE.json` as the starting point. The narrative summary lives in the newsletter,
never here — this folder is data only.
