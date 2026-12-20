# Hosted row updates

This is a runnable, single-framework comparison. The same application
updates a hosted grid using two public tui-lipan revisions. The
[historical interactive PTY trial](../README.md#historical-pty-audit) has
different programs and a different timing boundary.

See the [original trial](results/REPORT.md), [batch totals](results/rows.tsv)
and [machine metadata](results/host.json). This Linux trial ran on
20 December 2026 on logical CPU 5 of a Ryzen 7 9700X. The four compiler
jobs used CPUs 0–5 before timing. No physical core isolation was enforced.
Keep the process pairs when judging small changes.

Full mixed-width changes took 116.40 µs in the base build and 31.47 µs
in the candidate. The four process pairs agreed on the improvement,
with median paired changes from −73.2% to −72.7%. Unchanged ASCII with
all rows live rose from 7.83 to 8.52 µs. Its first pair gave −0.4%, then
the next three gave +9.1%, +8.9% and +9.3%. The difference warrants
follow-up across independent builds and process launches. This small
trial cannot identify a cause. All observations remain in the report.

## Follow-up

In the [combined trial](https://github.com/tui-lipan/tui-lipan/blob/be4e84deac23e6c80923f5baa7b8e6e231576b35/docs/rendering/experiments/qualification.md),
unchanged ASCII with 50 live rows fell from 7.93 to 6.77 µs against the
same baseline. The original slowdown varied across runs. Changes to
style resolution reduced measurable work and all four new pairs favored
the follow-up. The [raw batches](https://github.com/tui-lipan/tui-lipan/blob/be4e84deac23e6c80923f5baa7b8e6e231576b35/docs/rendering/data/qualification/rows.tsv)
can be audited with the command below. These are project measurements,
open to independent replication.

## Verify or time a new trial

Use Linux with Git, tar, Python 3.10+, rustup, a UTF-8 locale and the
native Rust build tools. Start at the repository root. Either command
below fetches public source, builds release binaries and verifies output.
Use the first for correctness alone. To collect timings use the second
instead, choosing a new output directory and a quiet, available CPU.

```sh
rustup toolchain install 1.96.1 --profile minimal
python3 framework/hosted.py --verify
```

```sh
python3 framework/hosted.py --cpu 3 --run runs/hosted
python3 framework/hosted.py --audit runs/hosted/rows.tsv
```

The commands above use the original comparison. To repeat the ASCII
investigation against the same base, add `--follow-up`. Verification
checks all three builds once in a shared Cargo target directory, as in CI.
Timing still compares only two builds and runs the full workload matrix.

```sh
python3 framework/hosted.py --follow-up --verify
python3 framework/hosted.py --follow-up --cpu 3 --run runs/hosted-follow-up
python3 framework/hosted.py --follow-up --audit runs/hosted-follow-up/rows.tsv
```

The timing command saves `rows.tsv` with 2,448 batch totals, `host.json`
with build and machine details, and a generated `REPORT.md`. The auditor
recomputes medians from the batch totals. Keep `host.json` beside `rows.tsv`
so the auditor can check the selected revisions and driver. The TSV labels
the second build `candidate` or `follow-up` to distinguish the trials even
when separated from their metadata. Save the repository revision beside
your results. Default CI runs correctness checks only.

## Sources and locks

All builds use the [public driver](https://github.com/tui-lipan/tui-lipan/blob/674186613cca86e2bd50513a03b4bb110688952b/benches/render_rows.rs)
from 67418661. The runner checks its SHA-256 and the MPL-2.0 license
of each build. Each build uses an isolated downstream [manifest](Cargo.toml.in)
with the pinned framework path, default features and `terminal`. The two
Cargo lockfiles differ only in lipan-render's version and registry checksum.

| Framework revision | Renderer | Lock |
| --- | --- | --- |
| [afb1f8fc](https://github.com/tui-lipan/tui-lipan/tree/afb1f8fc1fdb7a03f63f3ec49c5fc61382706bcb) | 0.1.1 | [base](afb1f8fc.lock) |
| [67418661](https://github.com/tui-lipan/tui-lipan/tree/674186613cca86e2bd50513a03b4bb110688952b) | 0.1.2 | [original candidate](67418661.lock) |
| [ASCII follow-up](https://github.com/tui-lipan/tui-lipan/tree/be4e84deac23e6c80923f5baa7b8e6e231576b35) | 0.1.2 | [same candidate lock](67418661.lock) |

The [earlier measurements](https://github.com/tui-lipan/tui-lipan/blob/674186613cca86e2bd50513a03b4bb110688952b/docs/rendering/experiments/mixed-width.md)
built the driver as a workspace benchmark with a local release candidate.
The independent downstream build uses published engine crates. The dependency
graph and code layout can differ. Keep fresh trials in their own series.

## Coverage and limits

Each executable creates a 160 × 50 application with a controlled clock.
It runs 17 content patterns with one live row or all rows sharing a source.
Patterns include counters, foreground changes, sparse edits, wide text,
combining accents and joined emoji. Before timing, the driver checks each
initial paint and 12 updates per case. It compares visible text, total
column widths, the style case's foreground and bold state, and the number
of damaged rows. A missing frame is permitted for an unchanged update.
The runner also requires all 408 update observations in the expected order.

Time includes clock advancement, key dispatch, live source mutation,
painting, damage generation and hosted acknowledgement when a frame is
available. It excludes ANSI encoding, PTY I/O and display. Each process
rotates the case order nine times. A batch warms up 32 frames then times
512. Four process pairs alternate which revision goes first. The report
takes the median batch mean per build and the median of percentage changes
paired by process and rotation. Batches from the same process are correlated.
