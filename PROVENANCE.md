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
