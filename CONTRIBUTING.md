# Contribute a measurement or adapter

Maintainers of every competing project are invited to improve their own
adapter. A faster implementation is welcome even when it changes the order
of the results. Please open an issue for benchmark design questions and a
pull request for concrete corrections.

## Keep the comparison fair

- Pick one track. For a renderer, specify grids, styles, output sink, flush
  and replay checks. For an emulator, specify bytes, fragmentation, scrollback,
  state checks and memory accounting. For an application framework, specify
  input events, fixture state, readiness, visible outcome and timing boundary.
- Match the other adapters' work. Show that initialization, parsing,
  allocation, output and validation land on the same side of each timer.
  Avoid precomputed answers and branches keyed to the benchmark pattern.
- Use deterministic public fixtures with a clear license. Keep private
  recordings, credentials, application patches and local paths out of Git.
  Describe the origin and license of each contribution in [provenance](PROVENANCE.md).
- Supply reproducible commands, pinned tools and dependencies, correctness
  checks, process order, warmup policy, raw observations and a generated report.
  Include regressions, exclusions, failed experiments and known limitations.
  Disclose project affiliations, funding and review status.
- For changes to the first renderer study, see the [public adapters](renderer/README.md#inspect-the-adapters).
  A proposal can link an upstream change or provide a separately licensed
  adapter here. Preserve the pinned baseline so old reports still reproduce.

## Before submitting

Run the following checks and include the outcome in your pull request.
For hosted framework changes also [check both locked builds](framework/hosted/README.md).
For protocol changes include fresh full trials in a separately named series.

```sh
python3 -m unittest test_records
python3 emulator/compare.py
python3 framework/compare.py
python3 verify_records.py
python3 -m unittest discover -s renderer
python3 renderer/study.py reference --fetch
python3 renderer/study.py run runs/review --smoke
```

Sign your commits with `git commit -s` under the
[Developer Certificate of Origin](https://developercertificate.org/).
Original infrastructure is contributed under MIT OR Apache-2.0.
Respect existing notices and licenses when adapting external code.
See [governance](GOVERNANCE.md) for review and corrections.
