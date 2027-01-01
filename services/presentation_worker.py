"""One-shot local CPU model worker. Only sanitized result metadata leaves the process."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pydicom
from PIL import Image
from pydicom.dataset import Dataset
from pydicom.uid import ExplicitVRLittleEndian
from pydicom.dataset import FileMetaDataset

from ml.xrv import (
    MODEL_VERSION,
    TARGET,
    WEIGHTS_FILE,
    WEIGHTS_SHA256,
    acquire_weights,
    infer_dataset,
    load_model,
)
from services.dicom import inspect

MAX_PIXELS = 4096 * 4096


def read_input(path: Path, image_format: str):
    if image_format == "dcm":
        inspect(path)
        ds = pydicom.dcmread(path)
        if (
            int(ds.Rows) * int(ds.Columns) > MAX_PIXELS
            or int(getattr(ds, "NumberOfFrames", 1)) != 1
        ):
            raise ValueError("unsupported DICOM dimensions or frame count")
        return ds
    with Image.open(path) as image:
        if (
            image.format not in ("PNG", "JPEG")
            or image.width * image.height > MAX_PIXELS
            or getattr(image, "n_frames", 1) != 1
        ):
            raise ValueError("unsupported image format or dimensions")
        pixels = np.array(image.convert("L"), dtype=np.uint8)
    ds = Dataset()
    ds.file_meta = FileMetaDataset()
    ds.file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds.Modality, ds.ViewPosition = "DX", "AP"
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.Rows, ds.Columns = pixels.shape
    ds.SamplesPerPixel = 1
    ds.BitsAllocated = ds.BitsStored = 8
    ds.HighBit = 7
    ds.PixelRepresentation = 0
    ds.PixelData = pixels.tobytes()
    return ds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--prepare-model", action="store_true")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--format", choices=("dcm", "png", "jpeg"), default="dcm")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.prepare_model:
        acquire_weights(args.model_dir)
        print("Verified model weights are cached.")
        return
    if not args.input or not args.output:
        parser.error("--input and --output are required for inference")
    try:
        weight_path = args.model_dir / WEIGHTS_FILE
        if (
            not weight_path.is_file()
            or hashlib.sha256(weight_path.read_bytes()).hexdigest() != WEIGHTS_SHA256
        ):
            raise ValueError("Run setup to prepare the verified model weights.")
        ds = read_input(args.input, args.format)
        model = load_model(args.model_dir)
        score, duration = infer_dataset(model, ds)
        result = {
            "score": score,
            "duration_ms": duration,
            "model_version": MODEL_VERSION,
            "score_target": TARGET,
            "modality": str(ds.Modality),
        }
    except (
        ValueError,
        RuntimeError,
        OSError,
        ImportError,
        AttributeError,
        NotImplementedError,
    ) as exc:
        # Never include raw DICOM metadata, paths or model tracebacks in the API.
        result = {
            "error": "Image/model processing failed. Use an approved frontal grayscale image, check the DICOM privacy gate, and run setup if dependencies or weights are missing.",
            "error_type": type(exc).__name__,
        }
    args.output.write_text(json.dumps(result), encoding="utf-8")


if __name__ == "__main__":
    main()
