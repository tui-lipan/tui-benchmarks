# Four terminal emulators

[Results](REPORT.md) compare Alacritty 0.26.0, libghostty-vt 1.0.2,
lipan-vt from the 0.2.0 release and rio-vt 0.5.32. The reference hosts are
a Ryzen 7 9700X and a hosted EPYC 7763. **Both are AMD.** Compiler versions,
scheduling and virtualization differ. Keep comparisons within a host.

## Recalculate

From the repository root, `python3 emulator/compare.py` checks the archive
and recomputes the tables. Add `--write` to regenerate the report.
[Raw measurements](reference/) include per-process timings, input lengths,
state digests, memory observations and host metadata.

## Reproduce

Use Linux with a native Rust toolchain, Zig 0.17.1, Python 3.10+, Git,
`taskset`, a C toolchain and readable `/proc/self/smaps_rollup`. Rust 1.96.1
was used locally and 1.100.1 in the hosted study. The following commands
fetch the [public driver and recorded corpus](https://github.com/tui-lipan/lipan-vt/tree/876b28cd1fe7f0cdc162ec852c6fa0561aa15b79/benches/standalone-vt).
Use a new output directory. Reserve a quiet CPU and allow time for four
release builds and several thousand process launches.

```bash
set -eu
rustup toolchain install 1.96.1 --profile minimal
export RUSTUP_TOOLCHAIN=1.96.1
test "$(zig version)" = 0.17.1
out="$PWD/runs/vt"
mkdir -p runs
mkdir "$out"
git clone --no-checkout https://github.com/tui-lipan/lipan-vt.git "$out/source"
(
  cd "$out/source"
  git checkout --detach 876b28cd1fe7f0cdc162ec852c6fa0561aa15b79
  export CARGO_TARGET_DIR="$PWD/target"
  suite=benches/standalone-vt
  cpu=$(python3 -c 'import os; print(min(os.sched_getaffinity(0)))')
  cargo test --locked --manifest-path "$suite/Cargo.toml"
  python3 "$suite/run.py" --build --cpu "$cpu" --out-dir "$out"
  python3 "$suite/history.py" --cpu "$cpu" --rotations 5 --out-dir "$out"
)
python3 emulator/compare.py --audit "$out" > "$out/REPORT.md"
```

This replays the release protocol. The older Ryzen archive also rotated
a fifth control executable in its seven history trials. The four engines
in this report had identical source and benchmark files at both upstream
revisions. The reproduction uses five four-engine history rotations like
the hosted run. The report excludes the old control and the upstream
driver's unrelated latency, resize, observation and application suites.

## Measurement boundary

Four separate release executables use the [shared Rust harness](https://github.com/tui-lipan/lipan-vt/tree/v0.2.0/benches/standalone-vt/crates/common/src).
Inspect the adapters for [Alacritty](https://github.com/tui-lipan/lipan-vt/blob/v0.2.0/benches/standalone-vt/crates/bench-alacritty/src/main.rs),
[Ghostty](https://github.com/tui-lipan/lipan-vt/blob/v0.2.0/benches/standalone-vt/crates/bench-ghostty/src/main.rs),
[lipan-vt](https://github.com/tui-lipan/lipan-vt/blob/v0.2.0/benches/standalone-vt/crates/bench-lipan/src/main.rs)
and [Rio](https://github.com/tui-lipan/lipan-vt/blob/v0.2.0/benches/standalone-vt/crates/bench-rio/src/main.rs).
The Ghostty adapter uses the C API through a patched source package,
ReleaseFast and a baseline CPU target. The adapters and original observations
come from the lipan-vt project.

Each process feeds a 120 × 40 terminal. Workload generation, engine
construction, PTY I/O, text extraction and rendering are outside the
timed interval. The 56 fixed and 24 variable read cases allow 2,000
history rows and run nine rotations each. The order changes by case and
rotation. A read size prefixed with ≤ means seeded fragmentation.

All four engines must do comparable work for a case to count. The raw
records retain 13 excluded cases. Alacritty lacks the tested DEC 2027
cluster behavior in eight emoji cases. Ghostty handles regional indicators
differently in two legacy emoji cases and retains zero history rows on
three erase-heavy streams where peers retain 2,000.

The [auditor](compare.py) checks rate arithmetic and fingerprints every
non-timing column across both archives. These include the input, engine
order, read sizes, seeds, expectations, viewport, history and cursor.
A new audit requires the same stable fields. Review the underlying
observations before accepting any drift. Only some cases have independent
expected outcomes. Matching digests cannot establish general conformance.

Among 67 comparable cases, all final viewport texts and cursors agree.
Styled digests differ in 16 cases involving foreground color on blank
cells. The report shows the 51 matching styled cases as a second view.
History digests can differ with soft-wrap conventions and eviction policy.

## Changing scrollback

The [generator](https://github.com/tui-lipan/lipan-vt/blob/v0.2.0/benches/standalone-vt/crates/common/src/history.rs)
writes 150,000 rows into 50,000 history slots. It covers timestamps,
compiler messages, streamed Markdown, localized edits and unique text.
Rollover measures the last 100,000 rows. The live harness validates cursor
position and retained text. The archive checks the final 49,000 lines by
digest and checks byte counts across engines, schedules and rotations.
Ghostty retained 49,998 history rows in the archived runs. Peers retained
50,000. PSS is the increase in proportional resident memory after feeding
the stream, before extraction or idle compression. It excludes the rest of
a terminal application.
