import pytest
import pydicom
from scripts.synthetic_dicom import create
from services.replay import inspect


def test_synthetic_dicom(tmp_path):
    path = tmp_path / "synthetic.dcm"
    create(path)
    study, modality = inspect(path)
    assert len(study) == 64
    assert modality == "DX"


def test_reject_unverified(tmp_path):
    path = tmp_path / "synthetic.dcm"
    create(path)
    ds = pydicom.dcmread(path)
    ds.PatientIdentityRemoved = "NO"
    ds.save_as(path, enforce_file_format=True)
    with pytest.raises(ValueError):
        inspect(path)


def test_reject_unprepared_patient_identifier(tmp_path):
    path = tmp_path / "synthetic.dcm"
    create(path)
    ds = pydicom.dcmread(path)
    ds.PatientID = "unprepared-test-id"
    ds.save_as(path, enforce_file_format=True)
    with pytest.raises(ValueError, match="patient ID"):
        inspect(path)
