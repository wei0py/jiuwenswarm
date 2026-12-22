"""Rebuild the MixPrecision wheel from the official WorkSwarm 0.2.10 wheel."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


SOURCE_WHEEL_SHA256 = "ef7d829c64b58466b184fc5e2f3d121dd2a646461b0835509f8ac969254ca46c"
BASE_VERSION = "0.2.10"
VERSION = f"{BASE_VERSION}+mixprecision.1"
SOURCE_ROOT = Path(__file__).resolve().parents[1]
PROCESS_CLI = Path("jiuwenswarm/channels/process_cli")


def build_wheel(source: Path, destination: Path) -> None:
    with source.open("rb") as stream:
        source_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    if source_hash != SOURCE_WHEEL_SHA256:
        raise ValueError("expected the official workswarm-0.2.10 wheel from the offline wheelhouse")

    destination.mkdir(parents=True, exist_ok=True)
    wheel = [sys.executable, "-m", "wheel"]
    with TemporaryDirectory(prefix="workswarm-mixprecision-") as work_dir:
        subprocess.run([*wheel, "unpack", str(source), "-d", work_dir], check=True)
        unpacked = Path(work_dir) / f"workswarm-{BASE_VERSION}"
        for name in ("kv_precision.py", "main.py", "model_options.py"):
            shutil.copyfile(SOURCE_ROOT / PROCESS_CLI / name, unpacked / PROCESS_CLI / name)

        info = unpacked / f"workswarm-{BASE_VERSION}.dist-info"
        metadata = info / "METADATA"
        metadata.write_bytes(
            metadata.read_bytes().replace(
                f"\nVersion: {BASE_VERSION}\n".encode(),
                f"\nVersion: {VERSION}\n".encode(),
                1,
            )
        )
        info.rename(unpacked / f"workswarm-{VERSION}.dist-info")
        subprocess.run([*wheel, "pack", str(unpacked), "-d", str(destination)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    build_wheel(args.source, args.destination)
