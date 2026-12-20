"""Audit the published 20-item PTY list trial. No application sources required."""

import argparse
import csv
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
APPS = {
    "bubbletea": "Bubble Tea 2.3.0", "cursive": "Cursive 0.21.1", "ink": "Ink 8.0.0",
    "iocraft": "iocraft 0.9.7", "opentui": "OpenTUI Core 0.9.17 (Bun)",
    "textual": "Textual 8.2.8", "tui-lipan": "tui-lipan cb3546f0",
    "vercel": "Vercel TUI 0.5.0",
}
CONTROLS = {
    "reference": "tui-lipan 1ee3f1db", "reference-live": "tui-lipan 1ee3f1db live",
    "tui-lipan-live": "tui-lipan cb3546f0 live",
}
KEYS = {"rapid": 80, "paced": 32}
BLOCKS = range(len(APPS) + len(CONTROLS))


def audit(rows):
    results = {}
    positions = {}
    seen = set()
    for r in rows:
        mode = r["mode"]
        app, block, pos = r["app"], int(r["block"]), int(r["position"])
        key = app, block, mode
        if key in seen or app not in APPS | CONTROLS or block not in BLOCKS:
            raise ValueError(f"duplicate or unknown process {key}")
        seen.add(key)
        if pos not in BLOCKS or (pos, block, mode) in positions:
            raise ValueError(f"invalid position {key}")
        positions[pos, block, mode] = app
        if int(r["compiler_active"]) != int(block in (0, 1)) or int(r["keys"]) != KEYS[mode]:
            raise ValueError(f"unexpected schedule {key}")
        latency, p95 = float(r["median_ns"]), float(r["p95_ns"])
        cpu = float(r["total_cpu_ns"]) / KEYS[mode]
        size = int(r["total_bytes"]) / KEYS[mode]
        values = latency / 1000, p95 / 1000, cpu / 1000, size, int(r["pss_kib"]) / 1024
        if p95 < latency or not all(math.isfinite(x) and x > 0 for x in values):
            raise ValueError(f"invalid observations {key}")
        results[key] = values
    if len(seen) != len(BLOCKS) ** 2 * len(KEYS):
        raise ValueError("incomplete trial")
    for pos, block, mode in positions:
        if positions[pos, block, mode] != positions[(pos + block) % len(BLOCKS), 0, "rapid"]:
            raise ValueError(f"incorrect rotation {pos} {block} {mode}")
    return results


def report(rows):
    data = audit(rows)
    lines = ["# Historical framework audit", "",
             "The [protocol](README.md) describes the 20-item application, the unavailable "
             "adapter sources and timing limits. These are medians of eleven process "
             "measurements. The last column excludes two blocks with compiler activity.", ""]
    for apps, group in [(APPS, "Ordinary list"), (CONTROLS, "Additional Lipan controls")]:
        for mode in KEYS:
            lines += [f"## {group}, {mode} input", "",
                      "| Application | Median µs | p95 µs | CPU µs/key | Bytes/key "
                      "| PSS MiB | Median µs without flagged blocks |",
                      "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
            for app, title in apps.items():
                sample = [data[app, block, mode] for block in BLOCKS]
                metrics = [median(column) for column in zip(*sample)]
                metrics.append(median(r[0] for r in sample[2:]))
                lines.append(f"| {title} | " + " | ".join(f"{n:.2f}" for n in metrics) + " |")
            lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate archived report")
    args = parser.parse_args()
    with (ROOT / "reference/applications.csv").open(newline="") as stream:
        result = report(csv.DictReader(stream))
    target = ROOT / "REPORT.md"
    if args.write:
        target.write_text(result)
    elif target.read_text() != result:
        raise ValueError("stale framework report")


if __name__ == "__main__":
    main()
