"""Aggregate local DICOM screening outcomes without emitting identifiers."""

import argparse
import json
from collections import Counter
from pathlib import Path

import pydicom
from services.replay import inspect


def audit(directory: Path):
    counts = Counter()
    files = list(directory.rglob("*.dcm"))
    passed = 0
    for path in files:
        ds = pydicom.dcmread(path, stop_before_pixels=True)
        counts.update(
            [
                f"modality:{ds.Modality}",
                f"view:{getattr(ds, 'ViewPosition', 'missing')}",
                f"identity marker present:{hasattr(ds, 'PatientIdentityRemoved')}",
                f"burned-in marker present:{hasattr(ds, 'BurnedInAnnotation')}",
            ]
        )
        try:
            inspect(path)
            passed += 1
        except ValueError as exc:
            counts[str(exc)] += 1
    return {
        "files": len(files),
        "bytes": sum(path.stat().st_size for path in files),
        "privacy_gate_pass": passed,
        "counts": dict(counts),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.directory), indent=2))
