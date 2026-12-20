# Historical framework audit

The [protocol](README.md) describes the 20-item application, the unavailable adapter sources and timing limits. These are medians of eleven process measurements. The last column excludes two blocks with compiler activity.

## Ordinary list, rapid input

| Application | Median µs | p95 µs | CPU µs/key | Bytes/key | PSS MiB | Median µs without flagged blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bubble Tea 2.3.0 | 17069.42 | 17127.27 | 61.08 | 7.78 | 5.62 | 17069.42 |
| Cursive 0.21.1 | 1082.13 | 1090.47 | 24.42 | 20.41 | 1.02 | 1082.02 |
| Ink 8.0.0 | 33543.40 | 34815.52 | 960.81 | 403.00 | 99.25 | 33543.40 |
| iocraft 0.9.7 | 42.87 | 47.15 | 42.00 | 68.09 | 2.79 | 42.49 |
| OpenTUI Core 0.9.17 (Bun) | 16217.87 | 16696.03 | 390.98 | 69.09 | 53.27 | 16217.74 |
| Textual 8.2.8 | 16416.12 | 17394.16 | 1248.21 | 2915.00 | 27.81 | 16403.90 |
| tui-lipan cb3546f0 | 10.23 | 14.40 | 9.64 | 28.56 | 6.32 | 10.19 |
| Vercel TUI 0.5.0 | 11.09 | 14.34 | 8.72 | 37.09 | 1.67 | 11.09 |

## Ordinary list, paced input

| Application | Median µs | p95 µs | CPU µs/key | Bytes/key | PSS MiB | Median µs without flagged blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bubble Tea 2.3.0 | 174.04 | 205.49 | 136.78 | 8.00 | 5.92 | 165.13 |
| Cursive 0.21.1 | 17223.69 | 24474.86 | 59.11 | 20.34 | 1.02 | 17241.37 |
| Ink 8.0.0 | 438.53 | 733.20 | 575.80 | 403.00 | 99.65 | 407.63 |
| iocraft 0.9.7 | 111.41 | 149.33 | 99.74 | 68.09 | 2.79 | 110.64 |
| OpenTUI Core 0.9.17 (Bun) | 234.97 | 695.94 | 490.53 | 69.09 | 53.32 | 224.28 |
| Textual 8.2.8 | 1394.97 | 1634.01 | 1363.76 | 2915.00 | 27.81 | 1372.73 |
| tui-lipan cb3546f0 | 70.06 | 113.50 | 60.75 | 28.59 | 6.32 | 58.62 |
| Vercel TUI 0.5.0 | 50.17 | 75.82 | 36.20 | 37.09 | 1.67 | 47.15 |

## Additional Lipan controls, rapid input

| Application | Median µs | p95 µs | CPU µs/key | Bytes/key | PSS MiB | Median µs without flagged blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tui-lipan 1ee3f1db | 10.24 | 15.37 | 9.16 | 28.56 | 6.40 | 10.21 |
| tui-lipan 1ee3f1db live | 7.60 | 10.73 | 6.43 | 28.56 | 7.33 | 7.60 |
| tui-lipan cb3546f0 live | 7.83 | 11.28 | 6.50 | 28.56 | 7.30 | 7.83 |

## Additional Lipan controls, paced input

| Application | Median µs | p95 µs | CPU µs/key | Bytes/key | PSS MiB | Median µs without flagged blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tui-lipan 1ee3f1db | 74.24 | 116.57 | 68.65 | 28.59 | 6.40 | 71.34 |
| tui-lipan 1ee3f1db live | 49.36 | 87.68 | 46.91 | 28.59 | 7.33 | 47.01 |
| tui-lipan cb3546f0 live | 46.51 | 77.24 | 39.25 | 28.59 | 7.30 | 43.89 |
