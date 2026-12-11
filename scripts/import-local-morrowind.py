#!/usr/bin/env python3
"""Reconstruct the user's local Morrowind split archive without publishing game data."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("archive", type=Path)
p.add_argument("--output", type=Path, default=Path("local-data/Data Files"))
a = p.parse_args()
archive = a.archive.resolve(strict=True)
output = a.output.resolve()
if any((output / n).exists() for n in ("Morrowind.esm", "Morrowind.bsa")):
    p.error("Output already contains game data. Choose a fresh directory.")
extractor = next((shutil.which(n) for n in ("7z", "7zz", "7za") if shutil.which(n)), None)
if not extractor:
    p.error("Install 7-Zip and put its command-line executable on PATH.")
output.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(dir=output) as staging:
    work = Path(staging)
    with zipfile.ZipFile(archive) as z:
        names = ["Morrowind.esm", "Morrowind_BSA_parts010-011.7z"] + [
            f"Morrowind.bsa.part{i:03d}" for i in range(1, 10)]
        for name in names:
            if z.namelist().count(name) != 1:
                raise ValueError(f"Missing or duplicated archive member: {name}")
            with z.open(name) as src, (work / name).open("wb") as dst:
                shutil.copyfileobj(src, dst)
    subprocess.run([extractor, "e", "-y", f"-o{work}",
                    str(work / "Morrowind_BSA_parts010-011.7z"),
                    "Morrowind.bsa.part010", "Morrowind.bsa.part011"], check=True)
    with (work / "Morrowind.bsa").open("wb") as out:
        for i in range(1, 12):
            part = work / f"Morrowind.bsa.part{i:03d}"
            expected = 29000000 if i < 11 else 20459500
            if part.stat().st_size != expected:
                raise ValueError(f"Incorrect size: {part.name}")
            with part.open("rb") as src:
                shutil.copyfileobj(src, out)
    records = []
    for name, magic, size in [("Morrowind.esm", b"TES3", 79837557),
                               ("Morrowind.bsa", bytes.fromhex("00010000"), 310459500)]:
        f = work / name
        if f.stat().st_size != size:
            raise ValueError(f"Incorrect size: {name}")
        with f.open("rb") as stream:
            if stream.read(4) != magic:
                raise ValueError(f"Incorrect header: {name}")
            stream.seek(0)
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        expected_hash = {
            "Morrowind.esm": "5c3c8c2cbd20e25901b59b3ece33d36b7ef0e3d60ad8d11828bcc61a5ead1647",
            "Morrowind.bsa": "3dcd5e6bfa08245521a53374bf733ee5c920df49103898a15aa31144ad64cf48",
        }[name]
        if digest != expected_hash:
            raise ValueError(f"SHA-256 mismatch: {name}")
        records.append({"name": name, "size": size, "sha256": digest})
    for item in records:
        (work / item["name"]).rename(output / item["name"])
    (output / "import-manifest.json").write_text(json.dumps(records, indent=2) + "\n")
print("Local reconstruction complete:", output)
print("No game binaries uploaded. Import does not qualify runtime loading.")
