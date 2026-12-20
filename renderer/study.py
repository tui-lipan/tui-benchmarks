"""Reproduce the two-renderer trial or audit a completed run using Python 3.10+."""

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
from itertools import groupby
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / "reference"
SOURCE = "https://github.com/tui-lipan/lipan-render.git"
RELEASE = "3ea9d0be1e00f79ede6ebc0bc1d8a75cbbc08c03"
TRIAL = "56f2c8426246cd1f315fd723b6770a58b84a26ec"
BASE = "20fd1e12fbe4f7341b141dde2cfd66218a64d1bf"
PEER = "0e801fd9808a94dbded47ddf86bea4f93049d64d"
GRID = "f9388e8dbb94731d056f99a8ff6b8f739951f9cda0cc7fa2672149cf6feafeb9"
LICENSE = "1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5"
DIGESTS = {
    "ansi.json": "07ccce08afc83eb44ef2346924602e58b7c0764718c3f1e08a3b1f824e882fa3",
    "termbox2-ansi.json": "d321658d3a8b187ffd75fcafc2ce21d4eb1aa367f1e263bc9a6c774e7f263286",
}
HOSTS = {
    "ryzen": "Ryzen 7 9700X",
    "xeon": "Xeon 6975P-C",
    "i7": "Core i7-8700B",
    "m1": "Apple M1 (virtual)",
}
SAMPLES = {
    "80-24": dict(row=900, dense=480, wide=400, syntax=240),
    "200-60": dict(steady=450, single=450, row=450, sparse=450,
                   dense=240, wide=200, syntax=120, gradient=80),
    "400-120": dict(row=112, dense=60, wide=50, syntax=30),
}
CASES = {f"{kind}-{size}": count for size, sizes in SAMPLES.items()
         for kind, count in sizes.items()}
ORDERS = (
    "termbox2 base candidate", "candidate termbox2 base", "base candidate termbox2",
    "termbox2 candidate base", "base termbox2 candidate", "candidate base termbox2",
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checkout(path):
    subprocess.run(["git", "clone", "--quiet", "--no-checkout", SOURCE, path], check=True)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=path)

    for sha in (RELEASE, TRIAL, BASE):
        require(hashlib.sha256(git("show", sha + ":LICENSE")).hexdigest() == LICENSE,
                f"unexpected license at {sha}")
    require(not git("diff", TRIAL, RELEASE, "--", "benches", "src"),
            "released implementation differs from trial")
    git("checkout", "--quiet", "--detach", TRIAL)


def import_evidence(check):
    # Only the public host metadata, peer observations and license enter the archive.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        checkout(path)
        keys = {"LICENSE": "LICENSE"}
        for host in HOSTS:
            for name in ("termbox2.csv", "host.json"):
                key = f"{host}/{name}"
                keys[key] = "docs/results/mixed/" + key
        for key, filename in keys.items():
            content = subprocess.check_output(["git", "show", f"{RELEASE}:{filename}"], cwd=path)
            target = REFERENCE / key
            if check:
                require(content == target.read_bytes(), f"public source differs for {key}")
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)


def read_pairs(path, blocks):
    host = json.loads((path / "host.json").read_text())
    require(host["blocks"] == blocks and host["termbox2"] == PEER
            and host["revisions"] == {"base": BASE, "candidate": TRIAL}
            and host["rustc"].startswith("rustc 1.96.0 ")
            and host["driver_sha256"] == GRID and host["term"] == "xterm-256color",
            f"unexpected trial configuration in {path}")
    pairs = {}
    with (path / "termbox2.csv").open(newline="") as stream:
        for record in csv.DictReader(stream):
            case = record["case"]
            block = int(record["block"])
            key = case, block
            require(key not in pairs, f"duplicate {key}")
            require(case in CASES and 0 <= block < blocks, f"unexpected {key}")
            require(record["order"] == ORDERS[block % len(ORDERS)], f"run order {key}")
            a, b = float(record["candidate_ns"]), float(record["termbox2_ns"])
            require(all(math.isfinite(x) and x > 0 for x in (a, b)), f"invalid timing {key}")
            require(float(record["termbox2_over_candidate"]) == b / a, f"ratio {key}")
            pairs[key] = a, b
    require(len(pairs) == blocks * len(CASES), f"incomplete case matrix in {path}")
    return pairs


def check_samples(path, pairs):
    for name, digest in DIGESTS.items():
        require(hashlib.sha256((path / name).read_bytes()).hexdigest() == digest,
                f"unexpected ANSI traces in {name}")
    pending = {(case, block, engine): ns for (case, block), times in pairs.items()
               for engine, ns in zip(("candidate", "termbox2"), times)}
    sizes = {}
    with gzip.open(path / "samples.csv.gz", "rt", newline="") as stream:
        rows = csv.DictReader(stream)

        def process(row):
            return row["case"], int(row["block"]), row["version"]

        for key, rows_for_process in groupby(rows, process):
            case, _, engine = key
            if engine == "base" or case.endswith("-160-50"):
                continue  # Exclude the within-project controls from the peer analysis.
            require(key in pending, f"unexpected process {key}")
            times = []
            for i, row in enumerate(rows_for_process):
                ns, size = int(row["ns"]), int(row["bytes"])
                require(ns > 0 and int(row["sample"]) == i, f"invalid observation {key} {i}")
                # Both pinned encoders emit nothing only for an unchanged grid.
                require((size == 0) == case.startswith("steady-"),
                        f"unexpected empty or nonempty output {key} {i}")
                require(size >= 0 and sizes.setdefault((case, engine, i % 2), size) == size,
                        f"unstable output length {key} {i}")
                times.append(ns)
            require(len(times) == CASES[case] and median(times) == pending.pop(key),
                    f"process count or median mismatch {key}")
    require(not pending, "missing raw samples")


def table(pairs, blocks):
    lines = ["| Workload | lipan-render µs | termbox2 µs | Paired ratio | Ratio range |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for case in CASES:
        left, right = zip(*(pairs[case, i] for i in range(blocks)))
        ratios = [b / a for a, b in zip(left, right)]
        lines.append(f"| {case} | {median(left)/1000:.2f} | {median(right)/1000:.2f} "
                     f"| {median(ratios):.2f}× | {min(ratios):.2f}–{max(ratios):.2f}× |")
    return "\n".join(lines)


def report(runs, blocks, *, archived=False):
    sections = ["# Prepared grid rendering", f"Each case has {blocks} paired blocks. "
                "Times are medians of process medians. The paired ratio divides termbox2 "
                "time by lipan-render time within each block, then takes the median. "
                "Above 1 favors lipan-render. Below 1 favors termbox2. "
                "The range spans the smallest and largest paired ratios."]
    if blocks == 2:
        sections.append("**Smoke test only.** Two blocks do not balance process order.")
    for name, path in runs.items():
        pairs = read_pairs(path, blocks)
        if not archived:
            check_samples(path, pairs)
        sections.extend([f"## {name}", table(pairs, blocks)])
    if archived:
        sections.insert(1, "The [protocol](README.md) defines the measured work. "
                        "These are [upstream measurements](reference/) from 20 December 2026 "
                        "for lipan-render 56f2c84 and termbox2 2.7.0. "
                        "Cross-machine differences include operating system and scheduler effects.")
    return "\n\n".join(sections) + "\n"


def reproduce(path, blocks):
    require(not path.exists(), "choose a new output directory")
    with tempfile.TemporaryDirectory() as tmp:
        checkout(tmp)
        subprocess.run([sys.executable, "benches/processors.py", str(path.resolve()),
                        "--termbox2", "--blocks", str(blocks)],
                       env={**os.environ, "RUSTUP_TOOLCHAIN": "1.96.0"},
                       cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    output = report({"Local run": path}, blocks)
    (path / "REPORT.md").write_text(output)
    print(output, end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "audit"):
        sub = commands.add_parser(name)
        sub.add_argument("directory", type=Path)
        sub.add_argument("--smoke", action="store_true", help="two blocks instead of twelve")
    ref = commands.add_parser("reference")
    ref.add_argument("--fetch", action="store_true", help="compare with upstream records")
    ref.add_argument("--write", action="store_true", help="regenerate files instead of checking")
    args = parser.parse_args()
    if args.command == "reference":
        if args.fetch:
            import_evidence(check=not args.write)
        records = {f"[{title}](reference/{key}/host.json)": REFERENCE / key
                   for key, title in HOSTS.items()}
        result = report(records, 12, archived=True)
        target = HERE / "REPORT.md"
        if args.write:
            target.write_text(result)
        else:
            require(target.read_text() == result, "stale report")
    elif args.command == "run":
        reproduce(args.directory, 2 if args.smoke else 12)
    else:
        print(report({"Local run": args.directory.resolve()}, 2 if args.smoke else 12), end="")


if __name__ == "__main__":
    main()
