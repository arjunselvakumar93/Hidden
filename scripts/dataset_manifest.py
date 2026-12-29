"""Manifest an already authorized local DICOM subset without patient identifiers."""

import argparse
import hashlib
import json
from pathlib import Path
from services.replay import inspect


def manifest(directory: Path):
    records = []
    for path in sorted(directory.rglob("*.dcm")):
        study, modality = inspect(path)
        records.append(
            {
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "study_id": study,
                "modality": modality,
            }
        )
    if not records:
        raise ValueError("No DICOM files found")
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(
        json.dumps(manifest(args.directory), indent=2), encoding="utf-8"
    )
