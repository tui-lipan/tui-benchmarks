# Compare two grid renderers

Start with the [results](REPORT.md) or inspect the [paired observations](reference/).
The trial asks how much time two adapters spend updating the same prepared
grid and writing the result to a buffered file. A smaller time is better.

## Run locally

Use a native Linux or macOS machine, Python 3.10+, Git, tar, rustup, a C17
compiler named `cc`, an available PTY and a UTF-8 locale. Linux needs
`lscpu`. A fresh trial downloads public Git history, locked crates and the
termbox2 header. Choose a quiet machine, keep build flags consistent and
use a new directory for each run. Run these commands from the repository root.

```sh
rustup toolchain install 1.96.0 --profile minimal
python3 renderer/study.py run runs/trial
python3 renderer/study.py audit runs/trial
```

On Linux the driver pins execution to the first permitted CPU. Use
`taskset -c 3 python3 renderer/study.py run runs/core3` to choose another
available CPU. Linux prefers a file in /dev/shm. macOS uses the system
temporary directory and normal scheduling. Rustup selects 1.96.0 for the
trial. Check the recorded compiler and processor in `host.json`.

A quick correctness run uses `run runs/smoke --smoke`. Include `--smoke`
when auditing those results. Two blocks leave execution order unbalanced.
CI runs this check on Linux and stores the artifacts. CI timings carry
no performance threshold.

## What changes

Each adapter paints every run into its back buffer. Updates alternate
between two prepared states. All sizes below are columns × rows.

| Case | Change on each update | Sizes |
| --- | --- | --- |
| steady | Paint identical ASCII again | 200 × 60 |
| single | Toggle the case of one center character | 200 × 60 |
| row | Toggle the middle row | All |
| sparse | Toggle every 333rd cell | 200 × 60 |
| dense | Toggle every character | All |
| wide | Exchange two-column CJK letters | All |
| syntax | Change text and truecolor foregrounds every six columns | All |
| gradient | Change text and color at every cell | 200 × 60 |

All means 80 × 24, 200 × 60 and 400 × 120. The timed interval includes
back-buffer writes, change detection, ANSI encoding and flush. Preparation,
layout, PTY delivery, actual display and teardown are outside the timer.
The C adapter uses a private PTY only to set geometry.

## Inspect the adapters

- [lipan-render 56f2c84](https://github.com/tui-lipan/lipan-render/blob/56f2c8426246cd1f315fd723b6770a58b84a26ec/benches/grid.rs)
  paints the prepared runs with `set_stringn` and emits the changed grid.
  The checkout verifies that the renderer and benchmarks match v0.1.2.
- [termbox2 2.7.0 adapter](https://github.com/tui-lipan/lipan-render/blob/56f2c8426246cd1f315fd723b6770a58b84a26ec/benches/peer/termbox.c)
  uses `tb_set_cell` for ASCII, `tb_print` for wide text and `tb_present`.
  It compiles with C17, `-O3` and 32-bit attributes.
- [Replay code](https://github.com/tui-lipan/lipan-render/blob/56f2c8426246cd1f315fd723b6770a58b84a26ec/benches/peer/replay.rs)
  exports both states from the Rust generator. Both adapters see the same
  prepared text, widths, positions and colors.
- [Process driver](https://github.com/tui-lipan/lipan-render/blob/56f2c8426246cd1f315fd723b6770a58b84a26ec/benches/processors.py)
  also runs the earlier lipan-render revision and six extra Unicode label
  cases. These controls have no peer comparison in this report.

## What can fail

Before measurement, the driver checks byte equality between the two Rust
revisions. It replays the initial screen and each transition from both
engines in lipan-vt 0.2.0 and requires every row of cells to agree.
This checks glyphs, width flags, colors and attributes across **48 states**.
It allows different cursor positions and byte sequences. The reference
emulator shares a maintainer with one renderer. Agreement cannot rule
out a shared error or establish behavior in other terminals.

For each update the driver checks output length against its matching
transition. The [auditor](study.py) verifies the trace digests from the
pinned study, sample numbering and counts, stable directional byte lengths,
process medians, execution order, complete coverage and recorded ratios.
Both pinned encoders emit zero bytes only for the unchanged grid. The
auditor checks this for every measured update in the peer comparison.
A mismatch fails the run. Future encoders can produce different valid
traces. Review those with replay and pin new digests in a new study.

## Read the data

Each process warms up for 32 updates. The [workload table in the auditor](study.py)
gives the exact sample counts. The driver shuffles cases with a fixed seed
and rotates the three binaries through every order twice across 12 blocks.

| File in a new run | Interpretation |
| --- | --- |
| host.json | Source, compiler, host, CPU and output metadata |
| ansi.json and termbox2-ansi.json | SHA-256 for initial, forward and reverse traces |
| samples.csv.gz | Individual updates in nanoseconds and bytes, including controls |
| termbox2.csv | One pair of process medians per case and block with execution order |
| pairs.csv and summary.csv | Comparison between the two Rust revisions only |
| REPORT.md | Generated peer comparison, one row per shared case |

The headline ratio for each case is the median of 12 within-block ratios.
Report the range alongside it. Samples inside a process are correlated.
A range spanning one signals changes in ordering between blocks. It gives
no confidence interval. Compare builds within one host. Processor,
virtualization, compiler, scheduling and storage can all vary across hosts.

The [archived records](reference/) preserve 768 block pairs from upstream.
They contain process medians. Individual update timings are available in
fresh runs. To verify those archived files against the public release and
check regeneration, run `python3 renderer/study.py reference --fetch`.
To intentionally rebuild both records and report append `--write`.
