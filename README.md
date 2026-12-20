# Terminal Benchmarks

Compare terminal software under a shared workload. Start with a question,
inspect the adapter and replay the output before interpreting a timing.

| Track | Question | Status |
| --- | --- | --- |
| [Renderer](renderer/) | How long does it take to paint a prepared grid and flush ANSI changes to a file? | [16 workloads on four configurations](renderer/REPORT.md) |
| Emulator | How quickly and accurately can a parser consume a fixed byte stream and update a screen? | No accepted runs yet |
| Application framework | How long does input take to produce the expected visible update through a PTY? | No accepted runs yet |

Each track has its own measurement boundary. We publish no combined score.
A renderer result cannot predict application responsiveness.

## Try it

With Python 3.10+ and a checkout, verify the archived measurements and
recompute the [report](renderer/REPORT.md) offline.

```sh
python3 renderer/study.py reference
python3 -m unittest discover -s renderer
```

For a new trial on Linux or macOS with Git, Rust, a C compiler and a
UTF-8 locale, follow the [renderer protocol](renderer/README.md).

```sh
rustup toolchain install 1.96.0 --profile minimal
python3 renderer/study.py run runs/first
```

The [paired records](renderer/reference/) come from the lipan-render
project. Its maintainers supplied the first driver, adapters and historical
results. These measurements have a disclosed project affiliation. Independent
replications, competing adapters and corrections are welcome, including
changes that reverse a result.

Read [how to contribute](CONTRIBUTING.md), [who decides](GOVERNANCE.md)
and [where the materials came from](PROVENANCE.md). Original infrastructure
is available under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE) at
your option. Imported records retain [MPL-2.0](renderer/reference/LICENSE).
