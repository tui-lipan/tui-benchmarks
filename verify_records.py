"""Check the two historical data sources. Supply the Actions ZIP while available."""

import argparse
import hashlib
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VT = ROOT / "emulator/reference"
APPS = ROOT / "framework/reference"
ZIP_HASH = "b2b78d0b98a32df870b6ae72c25e9a654f6e61f179acf72be3df85bef3cfadb4"
FILES = ["environment.json", "fixed-raw.tsv", "variable-raw.tsv",
         "history-environment.json", "history-raw.tsv"]


def check(local, source):
    if local.read_bytes() != source:
        raise ValueError(f"{local} differs from upstream")


def verify_repo(name, sha, records):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "clone", "--no-checkout", "--quiet",
                        f"https://github.com/tui-lipan/{name}.git", tmp], check=True)
        for local, filename in records.items():
            check(local, subprocess.check_output(["git", "show", f"{sha}:{filename}"], cwd=tmp))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path, help="original EPYC workflow ZIP")
    args = parser.parse_args()
    for line in (VT / "epyc.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((VT / "epyc" / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"EPYC checksum mismatch for {name}")
    if args.artifact:
        if hashlib.sha256(args.artifact.read_bytes()).hexdigest() != ZIP_HASH:
            raise ValueError("unexpected workflow archive")
        with zipfile.ZipFile(args.artifact) as archive:
            for name in FILES:
                prefix = "history/" if name.startswith("history-") else ""
                check(VT / "epyc" / name, archive.read(prefix + name))
    records = {VT / "ryzen" / f: f"docs/experiments/development-workloads/{f}" for f in FILES}
    records[VT / "LICENSE"] = "LICENSE"
    verify_repo("lipan-vt", "876b28cd1fe7f0cdc162ec852c6fa0561aa15b79", records)
    verify_repo("lipan-render", "3ea9d0be1e00f79ede6ebc0bc1d8a75cbbc08c03", {
        APPS / "LICENSE": "LICENSE",
        APPS / "applications.csv": "docs/results/applications.csv",
    })


if __name__ == "__main__":
    main()
