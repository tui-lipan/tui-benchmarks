# Application framework checks

[Verify hosted updates or run a paired trial](hosted/README.md) using the
same public Rust driver on two tui-lipan revisions. This workload stops at
hosted frame acknowledgement. It measures no other framework.

## Historical PTY audit

**Historical analysis only.** The [public observations](reference/applications.csv)
and [original protocol](https://github.com/tui-lipan/lipan-render/blob/v0.1.2/docs/results/METHOD.md#application-protocol)
support recalculation. The PTY driver and application adapters are unavailable
in the public source. We cannot independently replay the original correctness
checks, verify feature equivalence or run fresh trials from this checkout.

[Generated tables](REPORT.md) cover eight frameworks and three additional
Lipan controls. From the repository root run `python3 framework/compare.py`
to check the report or add `--write` to regenerate it. The audit checks
that each program occupies each position once across eleven blocks,
that both modes use the same order and that timing and resource counts
are valid. This study predates lipan-render 0.1.2.

### Workload

On 20 December 2026 a Linux Ryzen 7 9700X ran a selection list with
20 items on an 80 × 24 PTY. The ordinary Lipan program rebuilt one
multiline label. Its live control updated two labels. The integrated
revision was cb3546f0 with renderer d95c60c. The reference used 1ee3f1db.
All applications kept their own frame scheduling policies.

A fresh process received eight warmup inputs, one idle second, 80 rapid
inputs, then 32 paced inputs with seeded pauses of 41–77 ms. The driver
waited for libvterm to reconstruct the expected text, including the
vacated marker, before issuing another key. Timing ran from the key write
through the read carrying the last required byte. Final parsing, trailing
controls and physical display refresh were outside the interval. Total
bytes include draining the PTY.

P95 is the median of per-process nearest-rank p95s. CPU time covers all
process threads. PSS means proportional resident memory. Elapsed time can
include a wait for a frame cap. Read both CPU and latency columns.
The driver used CPU 1, programs used CPU 2 and a separate rendering
experiment ran concurrently. Two blocks showed compiler activity at their
boundaries. The report also shows medians excluding those blocks. The
absence of that flag cannot establish that the machine was idle.

A new comparison needs public, licensed applications, a PTY checker and
fresh raw observations for every candidate. We welcome adapter authors
from each project. Keep the archived series separate from any new results.
