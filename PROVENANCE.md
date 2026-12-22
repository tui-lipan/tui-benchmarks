# Provenance

The Python runner, auditor, tests, CI configuration and original writing
in this repository use MIT OR Apache-2.0. No application trees, patches,
credentialed sessions or private Git history are included.

| Material | Origin | Treatment |
| --- | --- | --- |
| Paired observations and host metadata | [Public v0.1.2 evidence](https://github.com/tui-lipan/lipan-render/tree/3ea9d0be1e00f79ede6ebc0bc1d8a75cbbc08c03/docs/results/mixed) | Eight unmodified source files under [MPL-2.0](renderer/reference/LICENSE) |
| Grid driver and peer adapters | [lipan-render 56f2c84](https://github.com/tui-lipan/lipan-render/tree/56f2c8426246cd1f315fd723b6770a58b84a26ec/benches) and [previous release](https://github.com/tui-lipan/lipan-render/tree/20fd1e12fbe4f7341b141dde2cfd66218a64d1bf) | MPL-2.0, fetched into temporary storage with license checks |
| C library | [termbox2.h](https://github.com/termbox/termbox2/blob/0e801fd9808a94dbded47ddf86bea4f93049d64d/termbox2.h) | MIT, fetched with its copyright and license by the driver, SHA-256 checked |
| Replay emulator | [lipan-vt 0.2.0](https://github.com/tui-lipan/lipan-vt/tree/v0.2.0) | MPL-2.0 development dependency in the upstream lockfile |

The imported files in each of `renderer/reference/{ryzen,xeon,i7,m1}/`
are `termbox2.csv` and `host.json`. Their [license](renderer/reference/LICENSE)
comes from the same public Git tree. The repository excludes the interim
EPYC records because that run used a different renderer revision. See
[the original study](https://github.com/tui-lipan/lipan-render/tree/v0.1.2/docs/results/mixed)
for that result and the rejected implementation.

The generated report shows recalculated medians and ranges with attribution.
It adds no new measurements to the archived study. For each new contribution
document authorship, source revision, redistribution terms and any edits.
Keep external dependencies in their original repositories where practical.

## Emulator records

The unmodified files in [ryzen](emulator/reference/ryzen/) come from the
[0.2.0 evidence](https://github.com/tui-lipan/lipan-vt/tree/876b28cd1fe7f0cdc162ec852c6fa0561aa15b79/docs/experiments/development-workloads).
The [epyc](emulator/reference/epyc/) files come from the same
[release commit's public workflow](https://github.com/tui-lipan/lipan-vt/actions/runs/50554658004).
The workflow ZIP was verified against its published SHA-256. Only fixed,
variable and changing-history raw measurements and their environment
files are reproduced with the [upstream license](emulator/reference/LICENSE).
The ZIP's two history files moved up one directory.

While GitHub retains artifact 17336926045, an authenticated reader can
check the archive against the committed files from the repository root.

```sh
mkdir -p runs
gh api repos/tui-lipan/lipan-vt/actions/artifacts/17336926045/zip > runs/epyc.zip
python3 verify_records.py --artifact runs/epyc.zip
```

Without a ZIP, `python3 verify_records.py` compares the EPYC files to
[recorded checksums](emulator/reference/epyc.sha256) and compares the
Ryzen and application files directly to pinned public Git objects.
The upstream [adapter workspace](https://github.com/tui-lipan/lipan-vt/tree/v0.2.0/benches/standalone-vt)
is fetched separately. Its dependencies include Alacritty (Apache-2.0),
Rio (MIT), and the MPL-2.0 Ghostty bindings with a separately licensed
[vendored source package](https://crates.io/crates/tui-lipan-ghostty-vt-src/0.3.0+libghostty-vt.1.0.2).
No engine, corpus or adapter code is redistributed here.

## Hosted framework trial

The [runner](framework/hosted.py) fetches public tui-lipan revisions and
the exact [MPL-2.0 benchmark](https://github.com/tui-lipan/tui-lipan/blob/674186613cca86e2bd50513a03b4bb110688952b/benches/render_rows.rs)
in temporary storage. The scratch Cargo package keeps that license. The
[dependency lockfiles](framework/hosted/) were generated offline using
Cargo 1.96.1 with the two public source archives and registry metadata.
No driver or framework source is vendored.

## Historical application records

The [application CSV](framework/reference/applications.csv) and
[license](framework/reference/LICENSE) are unchanged from the
[public renderer release](https://github.com/tui-lipan/lipan-render/blob/3ea9d0be1e00f79ede6ebc0bc1d8a75cbbc08c03/docs/results/applications.csv).
The report recalculates those observations. The audit cannot verify the
original programs or PTY checks. A reproducible successor needs a new,
independently licensed harness and public adapters.

## Full-file diff replication

[Original process medians](diff/ryzen.csv) are unchanged from
[lipan-diff d511f95](https://github.com/tui-lipan/lipan-diff/blob/d511f95d92c87e04fed8a3f4866c800902b9175b/docs/performance/data/2026-12-21-unseen.csv)
under its [MIT license](diff/LICENSE-MIT). The comparison checks the original
SHA-256 and validates both archives against the frozen rotation. The
[EPYC records](diff/process.csv) and summary came from [run 51031816176](https://github.com/tui-lipan/tui-benchmarks/actions/runs/51031816176).
The driver fetches CPython (PSF), curl (curl license), Git (GPL-2.0) and
lipan-diff (MIT OR Apache-2.0) in temporary storage. Git's xdiff runs in
a separate executable. No input blobs or adapter code are redistributed.
