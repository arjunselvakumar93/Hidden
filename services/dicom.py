"""Shared privacy gate for prepared research DICOM objects."""

import hashlib
import re
from pathlib import Path

import pydicom


def inspect(path: Path):
    ds = pydicom.dcmread(path, stop_before_pixels=True)
    if getattr(ds, "PatientIdentityRemoved", "") != "YES":
        raise ValueError("deidentification marker required")
    if getattr(ds, "BurnedInAnnotation", "") != "NO":
        raise ValueError("explicit no burned-in annotation required")
    if any(element.VR == "PN" and element.value for element in ds.iterall()):
        raise ValueError("identifying person name fields present")
    identifiers = (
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
    )
    if any(getattr(ds, keyword, "") for keyword in identifiers):
        raise ValueError("identifying fields present")
    patient_id = str(getattr(ds, "PatientID", "") or "")
    if (
        patient_id
        and patient_id != "SYNTHETIC"
        and not re.fullmatch(r"[a-f0-9]{32}", patient_id)
    ):
        raise ValueError("patient ID must be removed or prepared as a pseudonym")
    if any(element.tag.is_private for element in ds.iterall()):
        raise ValueError("private metadata requires review")
    if ds.Modality not in ("CR", "DX") or not ds.StudyInstanceUID:
        raise ValueError("unsupported imaging study")
    return hashlib.sha256(str(ds.StudyInstanceUID).encode()).hexdigest(), str(
        ds.Modality
    )
