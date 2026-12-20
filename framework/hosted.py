"""Build and validate hosted row updates, with optional process-paired timing."""

import argparse
import csv
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PINS = {
    "base": "afb1f8fc1fdb7a03f63f3ec49c5fc61382706bcb",
    "candidate": "674186613cca86e2bd50513a03b4bb110688952b",
}
FOLLOW_UP = {"base": PINS["base"], "follow-up": "be4e84deac23e6c80923f5baa7b8e6e231576b35"}
DRIVER = "d05c4e7d353fb9ba968c450888437d8badf0be567a382cd3e01e69bccd3c740b"
LICENSE = "1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5"
CONTENTS = ("unchanged ab abc counter sparse style mixed mixed_static mixed_sparse "
            "mostly_ascii wide combining emoji short_ab short_abc padded_ab padded_abc")
CASES = [(name, scope) for name in CONTENTS.split() for scope in ("one", "all")]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def build(root, revisions):
    checkout = root / "git"
    subprocess.run(["git", "init", "--quiet", checkout], check=True)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=checkout)

    git("fetch", "--quiet", "--no-tags", "--depth=1", "https://github.com/tui-lipan/tui-lipan.git",
        *(PINS | revisions).values())
    driver = git("show", PINS["candidate"] + ":benches/render_rows.rs")
    require(hashlib.sha256(driver).hexdigest() == DRIVER, "unrecognized row driver")
    binaries = {}
    for version, sha in revisions.items():
        license_hash = hashlib.sha256(git("show", sha + ":LICENSE")).hexdigest()
        require(license_hash == LICENSE, "unexpected upstream license")
        source = root / version / "source"
        source.mkdir(parents=True)
        subprocess.run(["tar", "-xf", "-"], input=git("archive", sha), cwd=source, check=True)
        app = source.parent / "app"
        (app / "src").mkdir(parents=True)
        (app / "src/main.rs").write_bytes(driver)
        shutil.copyfile(HERE / "hosted/Cargo.toml.in", app / "Cargo.toml")
        # Hold the driver and candidate dependencies fixed across both trials.
        lock = PINS["base" if version == "base" else "candidate"][:8] + ".lock"
        shutil.copyfile(HERE / "hosted" / lock, app / "Cargo.lock")
        # Save each executable before Cargo reuses the same name.
        target = root / "target"
        subprocess.run(["cargo", "+1.96.1", "build", "--release", "--locked",
                        "--target-dir", target], cwd=app, check=True)
        binaries[version] = shutil.copy2(target / "release/hosted-rows", root / version / "rows")
    return binaries


def verify(binary):
    lines = subprocess.check_output([binary, "--verify"], text=True).splitlines()
    expected = []
    for case, scope in CASES:
        for i in range(1, 13):
            expected.extend([f"frame\t{case}\t{scope}\t{i}", "end"])
    require(lines == expected, f"incomplete verification in {binary}")


def measure(binaries, out, pins):
    out.mkdir(parents=True)
    metadata = {
        "commits": pins,
        "driver_sha256": DRIVER,
        "rustc": subprocess.check_output(["rustc", "+1.96.1", "-Vv"], text=True),
        "system": platform.platform(),
        "arch": platform.machine(),
        "rustflags": os.getenv("RUSTFLAGS", ""),
        "cpu_affinity": sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
    }
    if Path("/proc/cpuinfo").exists():
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                metadata["processor"] = line.partition(":")[2].strip()
                break
    (out / "host.json").write_text(json.dumps(metadata, indent=2) + "\n")
    with (out / "rows.tsv").open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow("pair build case rows rotation frames ns".split())
        for pair in range(4):
            order = list(pins) if pair % 2 == 0 else list(reversed(pins))
            for version in order:
                batch = subprocess.check_output([binaries[version]], text=True)
                for row in csv.DictReader(io.StringIO(batch), delimiter="\t"):
                    writer.writerow([pair, version, row["case"], row["rows"], row["rotation"],
                                     row["frames"], row["total_ns"]])


def summarize(rows, pins=PINS):
    observations = {}
    for row in rows:
        key = row["case"], row["rows"], int(row["pair"]), int(row["rotation"]), row["build"]
        require(key not in observations, f"duplicate row {key}")
        require(int(row["ns"]) > 0 and int(row["frames"]) == 512, f"bad batch {key}")
        observations[key] = int(row["ns"]) / 512_000
    expected = {(case, scope, i, j, version) for case, scope in CASES
                for i in range(4) for j in range(9) for version in pins}
    require(observations.keys() == expected, "incomplete or unexpected trial matrix")
    title = "# Hosted row updates"
    if pins == FOLLOW_UP:
        title += " — ASCII follow-up"
    base_sha, candidate_sha = pins.values()
    lines = [title, "",
             "Median µs per update. A negative paired change means less time. "
             "These are two revisions of the same framework. PTY delivery, ANSI and "
             "display are outside the timer.", "",
             f"| Content | Live rows | {base_sha[:8]} | {candidate_sha[:8]} | Paired change |",
             "| --- | --- | ---: | ---: | ---: |"]
    for case, scope in CASES:
        def series(version):
            return [observations[case, scope, i, j, version]
                    for i in range(4) for j in range(9)]

        base, candidate = map(series, pins)
        change = median(100 * (b / a - 1) for a, b in zip(base, candidate))
        lines.append(f"| {case} | {scope} | {median(base):.2f} | {median(candidate):.2f} "
                     f"| {change:+.1f}% |")
    return "\n".join(lines) + "\n"


def audit(path, pins):
    host = path.with_name("host.json")
    if host.is_file():
        metadata = json.loads(host.read_text())
        require(metadata.get("commits") == pins and metadata.get("driver_sha256") == DRIVER,
                "trial revisions or driver do not match host.json")
    with path.open(newline="") as stream:
        return summarize(csv.DictReader(stream, delimiter="\t"), pins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--verify", action="store_true", help="build and verify without timing")
    action.add_argument("--run", type=Path, help="build, verify and time into a new directory")
    action.add_argument("--audit", type=Path, help="print a report from a completed rows.tsv")
    parser.add_argument("--cpu", type=int, help="pin the measurement phase on Linux")
    parser.add_argument("--follow-up", action="store_true",
                        help="run or audit the ASCII follow-up, or verify all three revisions")
    args = parser.parse_args()
    pins = FOLLOW_UP if args.follow_up else PINS
    if args.cpu is not None and (not args.run or not hasattr(os, "sched_setaffinity")
                                 or args.cpu not in os.sched_getaffinity(0)):
        parser.error("--cpu requires --run and an available Linux CPU")
    if args.audit:
        print(audit(args.audit, pins), end="")
        return
    require(not args.run or not args.run.exists(), "choose a new output directory")
    os.environ.pop("RENDER_ROWS_CASE", None)
    with tempfile.TemporaryDirectory() as tmp:
        revisions = (PINS | pins) if args.verify else pins
        binaries = build(Path(tmp), revisions)
        for name, binary in binaries.items():
            verify(binary)
            print(f"{name} passed 34 initial paints and 408 updates")
        if args.run:
            if args.cpu is not None:
                os.sched_setaffinity(0, {args.cpu})
            measure(binaries, args.run, pins)
            report = audit(args.run / "rows.tsv", pins)
            (args.run / "REPORT.md").write_text(report)
            print(report, end="")


if __name__ == "__main__":
    main()
