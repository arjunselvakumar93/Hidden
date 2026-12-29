"""TorchXRayVision research model with an explicit preprocessing contract."""

from pathlib import Path
import time
import hashlib
from uuid import uuid4
import httpx
import numpy as np
import pydicom

MODEL_VERSION = "xrv-1.3.5-densenet121-res224-all"
TARGET = "Pneumonia"
WEIGHTS_FILE = "nih-pc-chex-mimic_ch-google-openi-kaggle-densenet121-d121-tw-lr001-rot45-tr15-sc15-seed0-best.pt"
WEIGHTS_SHA256 = "56524913dd16a906422e8d8b66a7a5c46be1d82eb7ac012d8103776f1aa68899"
WEIGHTS_URL = (
    "https://github.com/mlmed/torchxrayvision/releases/download/v1/" + WEIGHTS_FILE
)


def acquire_weights(cache_dir: Path):
    cache_dir.mkdir(parents=True, exist_ok=True)
    target = cache_dir / WEIGHTS_FILE
    if (
        target.exists()
        and hashlib.sha256(target.read_bytes()).hexdigest() == WEIGHTS_SHA256
    ):
        return target
    partial = target.with_suffix(f".{uuid4().hex}.part")
    digest = hashlib.sha256()
    with httpx.stream(
        "GET", WEIGHTS_URL, follow_redirects=True, timeout=90
    ) as response:
        response.raise_for_status()
        with partial.open("wb") as stream:
            for chunk in response.iter_bytes():
                digest.update(chunk)
                stream.write(chunk)
    if digest.hexdigest() != WEIGHTS_SHA256:
        raise ValueError("model weight checksum mismatch")
    partial.replace(target)
    return target


def load_model(cache_dir: Path):
    import torch
    import torchxrayvision as xrv

    acquire_weights(cache_dir)
    torch.set_num_threads(2)
    return (
        xrv.models.DenseNet(weights="densenet121-res224-all", cache_dir=str(cache_dir))
        .cpu()
        .eval()
    )


def infer_dataset(model, ds):
    import torch
    import torchxrayvision as xrv

    if ds.Modality not in ("CR", "DX") or ds.PhotometricInterpretation not in (
        "MONOCHROME1",
        "MONOCHROME2",
    ):
        raise ValueError("unsupported chest radiograph pixel format")
    if getattr(ds, "ViewPosition", "") not in ("AP", "PA"):
        raise ValueError("frontal chest radiograph required")
    pixels = ds.pixel_array.astype(np.float32)
    if (
        pixels.ndim != 2
        or not np.isfinite(pixels).all()
        or pixels.max() == pixels.min()
    ):
        raise ValueError("invalid single-frame pixel data")
    # Normalize using the stored bit range; signed or nonzero rescaled pixel values require an explicit contract.
    if ds.PixelRepresentation != 0:
        raise ValueError("signed pixels require separate validation")
    maximum = float(2 ** int(ds.BitsStored) - 1)
    if pixels.min() < 0 or pixels.max() > maximum:
        raise ValueError("pixel range exceeds BitsStored")
    if ds.PhotometricInterpretation == "MONOCHROME1":
        pixels = maximum - pixels
    image = xrv.datasets.normalize(pixels, maximum)[None, ...]
    image = xrv.datasets.XRayCenterCrop()(image)
    image = xrv.datasets.XRayResizer(224)(image)
    tensor = torch.from_numpy(image.astype(np.float32)).unsqueeze(0)
    started = time.perf_counter()
    with torch.inference_mode():
        scores = model(tensor)[0].detach().cpu().numpy()
    duration = (time.perf_counter() - started) * 1000
    score = float(scores[model.pathologies.index(TARGET)])
    if not np.isfinite(score) or not 0 <= score <= 1:
        raise ValueError("invalid model output")
    return score, duration


def infer_file(model, path: Path):
    return infer_dataset(model, pydicom.dcmread(path))
