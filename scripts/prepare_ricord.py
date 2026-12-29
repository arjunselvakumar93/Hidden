"""Additional metadata minimization for this specific already-deidentified TCIA dataset."""

import argparse
import hashlib
from pathlib import Path

import pydicom
from pydicom.uid import generate_uid
from services.replay import inspect


def prepare(source: Path, destination: Path):
    ds = pydicom.dcmread(source)
    if ds.PatientIdentityRemoved != "YES" or ds.BurnedInAnnotation != "NO":
        raise ValueError("provider privacy markers required")
    if ds.Modality not in ("CR", "DX") or getattr(ds, "ViewPosition", "") not in (
        "AP",
        "PA",
    ):
        return False
    if str(ds.PatientName) != str(ds.PatientID) or getattr(ds, "PatientBirthDate", ""):
        raise ValueError(
            "source does not match reviewed pseudonym-only metadata pattern"
        )
    # Keep upstream de-identified study/series IDs; derive a stable ID for the modified instance.
    ds.SOPInstanceUID = generate_uid(
        entropy_srcs=[str(ds.SOPInstanceUID), "hidden-ricord-redaction-v1"]
    )
    ds.file_meta.MediaStorageSOPInstanceUID = ds.SOPInstanceUID
    ds.PatientID = hashlib.sha256(str(ds.PatientID).encode()).hexdigest()[:32]
    ds.remove_private_tags()
    for element in ds.iterall():
        if element.VR == "PN":
            element.value = ""
    for keyword in (
        "PatientBirthDate",
        "PatientBirthTime",
        "PatientAddress",
        "PatientTelephoneNumbers",
        "OtherPatientIDs",
        "OtherPatientNames",
        "OtherPatientIDsSequence",
        "AccessionNumber",
        "InstitutionName",
        "InstitutionAddress",
        "ReferringPhysicianName",
        "OperatorsName",
    ):
        if keyword in ds:
            del ds[keyword]
    destination.parent.mkdir(parents=True, exist_ok=True)
    ds.save_as(destination, enforce_file_format=True)
    inspect(destination)
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    files = list(args.source.glob("*.dcm"))
    written = sum(prepare(path, args.output / path.name) for path in files)
    print(f"Prepared {written} frontal images of {len(files)} source images")
