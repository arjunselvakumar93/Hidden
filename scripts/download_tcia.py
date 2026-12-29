"""Retrieve a bounded native-DICOM subset of an approved TCIA collection.

Only public MIDRC-RICORD-1C data is supported. Downloaded images remain in data/.
"""

import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import httpx
import pydicom

BASE = "https://services.cancerimagingarchive.net/nbia-api/services/v1"
COLLECTION = "MIDRC-RICORD-1C"
MAX_SERIES_BYTES = 100 * 1024 * 1024


def select_series(records, count):
    selected = {}
    for entry in sorted(records, key=lambda row: row["SeriesInstanceUID"]):
        if entry.get("Modality") in {"CR", "DX"} and entry.get("StudyInstanceUID"):
            selected.setdefault(entry["StudyInstanceUID"], entry)
    return list(selected.values())[:count]


def fetch(output: Path, count: int):
    output.mkdir(parents=True, exist_ok=True)
    records = []
    with httpx.Client(base_url=BASE, timeout=90, follow_redirects=True) as client:
        response = client.get("getSeries", params={"Collection": COLLECTION})
        response.raise_for_status()
        chosen = select_series(response.json(), count)
        if len(chosen) < count:
            raise RuntimeError(f"Only {len(chosen)} eligible studies returned")
        for entry in chosen:
            series = entry["SeriesInstanceUID"]
            with client.stream(
                "GET", "getImage", params={"SeriesInstanceUID": series}
            ) as response:
                response.raise_for_status()
                archive = bytearray()
                for chunk in response.iter_bytes():
                    archive.extend(chunk)
                    if len(archive) > MAX_SERIES_BYTES:
                        raise ValueError("series archive exceeds configured size limit")
            with ZipFile(io.BytesIO(archive)) as zipped:
                for member in zipped.infolist():
                    if member.is_dir() or not member.filename.lower().endswith(".dcm"):
                        continue
                    if member.file_size > MAX_SERIES_BYTES:
                        raise ValueError("DICOM member exceeds configured size limit")
                    raw = zipped.read(member)
                    dataset = pydicom.dcmread(io.BytesIO(raw), stop_before_pixels=True)
                    if str(dataset.StudyInstanceUID) != entry["StudyInstanceUID"]:
                        raise ValueError("study UID differs from TCIA metadata")
                    digest = hashlib.sha256(raw).hexdigest()
                    (output / f"{digest}.dcm").write_bytes(raw)
                    records.append(
                        {
                            "sha256": digest,
                            "study_id": hashlib.sha256(
                                str(dataset.StudyInstanceUID).encode()
                            ).hexdigest(),
                            "modality": str(dataset.Modality),
                        }
                    )
    if not records:
        raise RuntimeError("no DICOM images returned")
    (output / "manifest.json").write_text(
        json.dumps(
            {"collection": COLLECTION, "license": "CC BY-NC 4.0", "records": records},
            indent=2,
        ),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {"files": len(records), "studies": len({r["study_id"] for r in records})}
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--output", type=Path, default=Path("data/ricord"))
    args = parser.parse_args()
    if not 1 <= args.count <= 100:
        parser.error("count must be between 1 and 100")
    fetch(args.output, args.count)
