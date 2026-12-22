"""Recompute the paired comparison from the two process-level archives."""

import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
ORIGINAL = "b14b374e31ed3f51f535786d659c2b7f80d962617bd63fbc43df8c13b35314a6"
ENGINES = ("lipan-diff", "similar", "imara-histogram", "imara-myers",
           "git-myers", "git-minimal", "git-histogram", "git-patience")
ORDER = (0, 1, -1, 2, -2, 3, -3, 4)


def read(path):
    samples = defaultdict(dict)
    counts = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            case, engine = row["case"], row["engine"]
            block, slot = int(row["round"]), int(row["position"])
            time, count = float(row["median_us"]), int(row["changed_lines"])
            key = case, engine
            if (not 0 <= block < 8 or not 0 <= slot < 8
                    or engine != ENGINES[(block + ORDER[slot]) % 8]
                    or block in samples[key] or not math.isfinite(time)
                    or time <= 0 or count < 0 or count != counts.setdefault(key, count)):
                raise ValueError(f"{path}: invalid observation {row}")
            samples[key][block] = time
    cases = {case for case, _ in samples}
    if len(cases) != 45 or any(len(samples[case, engine]) != 8
                              for case in cases for engine in ENGINES):
        raise ValueError(f"{path}: incomplete sample")
    ratios = {}
    for case in cases:
        own, *others = [median(samples[case, e].values()) for e in ENGINES]
        ratios[case] = min(others) / own
    return ratios, counts


def main():
    first = HERE / "ryzen.csv"
    if hashlib.sha256(first.read_bytes()).hexdigest() != ORIGINAL:
        raise ValueError("Original observations differ from lipan-diff d511f95")
    original, edits = read(first)
    repeat, new_edits = read(HERE / "process.csv")
    if edits != new_edits:
        raise ValueError("Different inputs, engines or edit counts")
    print("| Group | Ryzen wins | Runner wins | Ryzen ratio | Runner ratio |")
    print("| --- | ---: | ---: | ---: | ---: |")
    groups = sorted({case.split("-", 1)[0] for case in original})
    for group in groups + ["All"]:
        cases = [c for c in original if group == "All" or c.startswith(group + "-")]
        a, b = ([run[c] for c in cases] for run in (original, repeat))
        print(f"| {group} | {sum(x > 1 for x in a)}/{len(a)} | "
              f"{sum(x > 1 for x in b)}/{len(b)} | {median(a):.2f} | {median(b):.2f} |")
    print("\n| Case without a strict win on both hosts | Ryzen ratio | Runner ratio |")
    print("| --- | ---: | ---: |")
    for case in sorted(original):
        if min(original[case], repeat[case]) <= 1:
            print(f"| `{case}` | {original[case]:.3f} | {repeat[case]:.3f} |")


if __name__ == "__main__":
    main()
