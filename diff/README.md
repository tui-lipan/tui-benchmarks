# Does the 45-file comparison reproduce on a second CPU?

**The same side won on 44 of 45 files.** Against the fastest of seven
alternatives on each file, lipan-diff won 41 times on the original Ryzen 7
9700X and 42 times on a hosted EPYC 9V45. The median ratio was 1.69 on
Ryzen and 1.78 on EPYC. [See the paired results and all losses](REPORT.md).

Only CPython's `peg_api.c` changed sides. On EPYC, lipan-diff took
1.24 µs against 1.31 µs for imara Histogram. A difference this small in
one trial is weak evidence of a change in rank. Both machines favored
other engines on `msi.props`, `configure` and `unicodedata_db.h`. The two
generated files alone account for 64% of lipan-diff's summed EPYC time.
Summing once per file on EPYC gives 15.15 ms for lipan-diff, 16.34 ms
for imara Histogram and 12.89 ms for a hypothetical chooser of the fastest
alternative on every file. The equal-weight median answers a different
question from that total.

## What stayed fixed

The [original study](https://github.com/tui-lipan/lipan-diff/blob/d511f95d92c87e04fed8a3f4866c800902b9175b/docs/performance/2026-12-21-unseen.md)
froze 45 CPython and curl pairs before tuning. We fetched that study
revision, including its unchanged pre-tuning library, exact Rust lockfile
(similar 3.3.0 and imara-diff 0.2.0), Git 2.56.1, and all four input commits.
The Rust and C executables compare in-memory text and visit every output
line. Each process checks script replay, warms up once and reports the
median of 25 calls. Eight processes per engine per file rotate through
all positions. The per-file ratio divides the fastest competing eight-process
median by lipan-diff's median. Above one favors lipan-diff.

All 360 engine/file edit counts matched across hosts. The upstream driver
cross-checked Git counts and its [summary](summary.txt) checked shortest
distances independently. lipan-diff produced a shortest script on 41 files.
The original [Ryzen observations](ryzen.csv) came from Linux with GCC
16.2.1. The [replication](process.csv) used one pinned logical CPU in a
[Linux VM with GCC 13.3.0](host.txt). The [job](https://github.com/tui-lipan/tui-benchmarks/actions/runs/51031816176)
finished building before measurement and ran no other workload concurrently.
VM scheduling, compiler and host differences preclude attributing changes
to CPU architecture alone. This is a Lipan project replication without
independent review. No external sponsor was identified for this run.

## Reproduce

From the repository root, recompute the comparison offline with Python 3.10+.

```sh
python3 diff/compare.py | diff -u diff/REPORT.md -
```

For a new trial on Linux install Rust 1.96.1 with rustup, GCC, GNU make,
zlib headers, Git, Python and taskset. Pick an idle host and a fresh output
path. Set CPU to an allowed logical CPU or omit it to use the first one.

```sh
bash diff/run.sh runs/repeat
```

The [manual workflow](../.github/workflows/diff.yml) runs the same command
on a fresh runner. Keep each trial's host, process and summary files
together. To compare it with Ryzen, copy `diff/` to a scratch directory,
replace the copy's `process.csv` with the new file and run its `compare.py`.
