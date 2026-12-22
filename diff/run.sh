#!/usr/bin/env bash
# Run from the repository root on Linux. Keep builds out of the timed interval.
set -euo pipefail
out=$(realpath -m "${1:?supply a new output directory}")
mkdir -p "$(dirname "$out")"
mkdir "$out"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
fetch() {
    local dir=$1 repo=$2
    shift 2
    git init -q "$dir"
    git -C "$dir" fetch -q --depth=1 "https://github.com/$repo.git" "$@"
}
fetch study tui-lipan/lipan-diff d511f95d92c87e04fed8a3f4866c800902b9175b
git -C study checkout -q --detach FETCH_HEAD
fetch git git/git 03b41523c576f26ad34085378717a0c1b287470f
git -C git checkout -q --detach FETCH_HEAD
fetch cpython python/cpython 0fb18b02c8ad56299d6a2910be0bab8ad601ef24 60403a5409ff2c3f3b07dd2ca91a7a3e096839c7
fetch curl curl/curl a3bd1dda12ec79cd63e0d81df4ec4b1fbbbcfa1b b1ef0e1a01c0bb6ee5367bd9c186a603bde3615a
make -s -C git -j4 CFLAGS=-O3 NO_GETTEXT=YesPlease NO_CURL=YesPlease \
    NO_OPENSSL=YesPlease NO_RUST=YesPlease git libgit.a
export PATH="$work/git:$PATH" GIT_EXEC_PATH="$work/git"
cd study
cc -Wall -Wextra -Werror -O3 -I"$work/git" benchmarks/xdiff.c \
    "$work/git/libgit.a" -lz -lpthread -o "$work/xdiff"
export CARGO_TARGET_DIR="$work/target" RUSTUP_TOOLCHAIN=1.96.1
cargo build --manifest-path benchmarks/Cargo.toml --release --locked
cpu=${CPU:-$(python3 -c 'import os; print(min(os.sched_getaffinity(0)))')}
{
    date -u
    uname -srm
    LC_ALL=C lscpu | grep -E '^(Model name|CPU\(s\)|Thread\(s\) per core|Hypervisor vendor|Architecture):'
    echo "Logical CPU $cpu"
    git version
    rustc --version
    cc -dumpfullversion
    python3 --version
} | tee "$out/host.txt"
sleep 5
taskset -c "$cpu" python3 -B benchmarks/compare.py \
    "$work/target/release/diff-comparison" "$work/xdiff" \
    --unseen "$work/cpython" "$work/curl" > "$out/process.csv"
python3 -B benchmarks/summarize-unseen.py "$out/process.csv" "$work/cpython" "$work/curl" \
    | tee "$out/summary.txt"
