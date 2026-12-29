# Model card: TorchXRayVision DenseNet-121

Selected model: densenet121-res224-all, TorchXRayVision 1.3.5. Source library Apache 2.0; main-library weights CC BY 4.0. Attribute the authors and source. https://github.com/mlmed/torchxrayvision/blob/main/LICENSE

This model was trained across multiple chest radiography datasets for research. Hidden selects the Pneumonia output as a named experimental score. This is a research score, not a clinically validated diagnosis or probability of COVID. The original model exposes 18 pathology outputs and normalizes its scores around training-set operating points.

Preprocessing checks frontal AP/PA, grayscale, unsigned pixels and valid stored bit range; it inverts MONOCHROME1, normalizes to the TorchXRayVision input scale, center-crops and resizes to 224x224. The model weights are cached locally, excluded from Git. No model evaluation is claimed. RICORD is a COVID-positive collection; it is not suitable by itself for general pneumonia calibration or diagnostic evaluation.

Run local inference with python -m benchmarks.model_inference data/ricord-prepared after installing the optional ML dependencies and reviewing the source dataset.

Runtime evidence: 19 real frontal images processed successfully. CPU forward pass p50 240.56 ms, p95 403.80 ms, p99 590.03 ms. Score range 0.001373–0.644603. Weight SHA-256 is pinned from the downloaded official release asset. See docs/benchmarks.md. No performance claim beyond the measured research run.
