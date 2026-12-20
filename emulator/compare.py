"""Audit upstream ingestion and history observations from the pinned emulator trial."""

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
VERSION = "876b28cd1fe7f0cdc162ec852c6fa0561aa15b79"
RYZEN = "f78bac2a19da62d1d8b321eec36f418fe2e495f4"
ENGINES = {"alacritty_terminal": "0.26.0", "libghostty-vt": "1.0.2",
           "lipan-vt": "local", "rio-vt": "0.5.32"}
COLUMNS = "Alacritty | Ghostty | lipan-vt | Rio"
# The two archives agree byte for byte after omitting the two timing columns.
STATES = {
    "fixed": "80aa087f0b855baac324c10522297ef27dd68694c04941b1564f353f62b60526",
    "variable": "e6057af60c96944ee82c2a2e1730bae570d9aeffa0905164966f3e1d35f6c39a",
}
TAILS = {
    "timestamp": (11850000, "a04ad35937ceb66a"),
    "compiler": (13189224, "2c020a3618c71b18"),
    "markdown": (5250061, "0ca9e5008ef98a7d"),
    "localized": (11850000, "ff086a7ab1dda291"),
    "unique": (12300000, "b455dd33412959d9"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def records(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def environment(path, revision):
    data = json.loads(path.read_text())
    require(data["git_head"] == revision, f"revision mismatch in {path}")
    for name, version in ENGINES.items():
        require(data["engines"][name]["version"] == version, f"{name} version")
    return data


def ingestion(path, suite):
    samples = defaultdict(lambda: defaultdict(list))
    states = hashlib.sha256()
    for row in records(path / f"{suite}-raw.tsv"):
        signature = (v for k, v in row.items() if k not in ("elapsed_ms", "mib_s"))
        states.update(("\t".join(signature) + "\n").encode())
        engine = row["engine"]
        case = (row["input"], row.get("chunk_bytes", "≤" + row.get("max_chunk", "")))
        require(row["expected"] in {"ok", "na"}, f"expectation failed for {engine} {case}")
        rate, elapsed = float(row["mib_s"]), float(row["elapsed_ms"])
        require(rate > 0 and elapsed > 0 and math.isclose(
            rate * elapsed, int(row["input_bytes"]) * 1000 / 2**20, rel_tol=1e-5
        ), f"inconsistent rate for {engine} {case}")
        samples[case][engine].append(row)

    require(states.hexdigest() == STATES[suite], f"{suite} workload, order or terminal state drift")
    for (name, chunk), results in samples.items():
        if name in {"sync", "raw", "emoji", "em"}:
            continue
        require(set(results) == ENGINES.keys(), f"missing engine for {name}")
        rows = [r for group in results.values() for r in group]
        require(len({(r["vp_text_digest"], r["cursor"]) for r in rows}) == 1,
                f"viewport text or cursor mismatch for {name}")
        rates = {e: median(float(r["mib_s"]) for r in results[e]) for e in ENGINES}
        same_style = len({r["vp_digest"] for r in rows}) == 1
        yield name, chunk, rates, same_style


def history(path, rotations, baseline):
    engines = set(ENGINES) | ({"baseline"} if baseline else set())
    columns = ["mib_s", "rollover_mib_s", "active_pss_kib"]
    trials = {}
    counts = {}
    for row in records(path / "history-raw.tsv"):
        engine, name, schedule = row["engine"], row["input"], row["reads"]
        index = int(row["rotation"])
        key = name, schedule, engine, index
        require(engine in engines and 0 <= index < rotations and key not in trials, f"unexpected {key}")
        require((int(row["bytes"]), row["tail_digest"]) == TAILS[name], f"wrong input or tail {key}")
        count = int(row["history"])
        require(49000 <= count <= 50000 and counts.setdefault((engine, name), count) == count,
                f"history length changed {key}")
        trials[key] = [float(row[k]) for k in columns]
        require(all(math.isfinite(x) and x > 0 for x in trials[key]), f"invalid values {key}")
    require(len(trials) == 15 * rotations * len(engines), "incomplete history matrix")
    for name in TAILS:
        for schedule in ("64", "4096", "variable63"):
            values = {}
            for engine in ENGINES:
                series = [trials[name, schedule, engine, i] for i in range(rotations)]
                values[engine] = [median(column) for column in zip(*series)]
            yield name, schedule.replace("variable", "≤"), values


def leads(cases):
    counts = Counter()
    for _, _, rates, _ in cases:
        leaders = [engine for engine in rates if rates[engine] == max(rates.values())]
        counts[leaders[0] if len(leaders) == 1 else "tie"] += 1
    return ", ".join(f"{e} {counts[e]}" for e in [*ENGINES, "tie"])


def report(path, revision):
    env = environment(path / "environment.json", revision)
    hist = environment(path / "history-environment.json", revision)
    require(env["cpu_model"] == hist["cpu_model"] and env["pinned_cpu"] == hist["pinned_cpu"],
            "history and input hosts differ")
    require(all(env["rotations"][s] == 9 for s in STATES), "unexpected ingestion rotations")
    rotations = hist["rotations"]
    require(rotations == (7 if revision == RYZEN else 5), "unexpected history rotations")
    cases = [case for suite in STATES for case in ingestion(path, suite)]
    exact = [case for case in cases if case[-1]]
    lines = [f"## {env['cpu_model']}", "",
             f"{env['rustc']}, CPU {env['pinned_cpu']}. Nine ingestion rotations "
             f"and {rotations} history rotations.", "",
             f"Highest median MiB/s among {len(cases)} cases with matching viewport text "
             f"and cursor — {leads(cases)}.", "",
             f"Restricting to {len(exact)} with matching styled viewport digests — {leads(exact)}.", "",
             f"| Input | Read bytes | {COLUMNS} | Style match |",
             "| --- | ---: | ---: | ---: | ---: | ---: | --- |"]
    for name, chunk, rates, same in cases:
        numbers = " | ".join(f"{rate:.2f}" for rate in rates.values())
        size = "whole" if chunk == "9999999" else chunk
        lines.append(f"| {name} | {size} | {numbers} | {'yes' if same else 'no'} |")
    lines += ["", "### Changing history", "",
              "Each entry gives whole-stream MiB/s, rollover MiB/s and active PSS increase in MiB.", "",
              f"| Input | Read bytes | {COLUMNS} |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name, schedule, metrics in history(path, rotations, revision == RYZEN):
        values = " | ".join(f"{rate:.1f} / {roll:.1f} / {pss/1024:.2f}"
                            for rate, roll, pss in metrics.values())
        lines.append(f"| {name} | {schedule} | {values} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--audit", type=Path, help="directory with new v0.2.0 observations")
    mode.add_argument("--write", action="store_true", help="regenerate archived report")
    args = parser.parse_args()
    if args.audit:
        print(report(args.audit, VERSION))
        return
    sections = ["# Emulator ingestion and scrollback",
                "See the [protocol and exclusions](README.md) before comparing engines. "
                "The two hosts differ in compiler, scheduling and virtualization. "
                "Each rate is the median of process measurements."]
    for name, sha in [("ryzen", RYZEN), ("epyc", VERSION)]:
        sections.append(report(ROOT / "reference" / name, sha))
    content = "\n\n".join(sections) + "\n"
    target = ROOT / "REPORT.md"
    if args.write:
        target.write_text(content)
    else:
        require(target.read_text() == content, "stale emulator report")


if __name__ == "__main__":
    main()
