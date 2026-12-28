# Medical imaging data sources

Selected for non-commercial research integration: TCIA MIDRC-RICORD-1C, native CR/DX DICOM chest radiographs. The collection contains 998 studies, 1,257 images and approximately 11 GB. Its listed license is CC BY-NC 4.0. Use only for non-commercial research and cite the collection and contributing institutions. TCIA performs DICOM de-identification; Hidden still requires independent privacy review, including burned-in annotations, private tags and patient-identifying fields.

The NBIA public search API supports series queries and ZIP downloads. Download a bounded subset with:

```powershell
python -m scripts.download_tcia --count 20 --output data/ricord
python -m scripts.dataset_manifest data/ricord data/ricord/verified.json
```

The downloader selects one series per unique study and writes hash-based local filenames. Local data and manifests are ignored by Git. It preserves original DICOM contents and does not fabricate privacy attributes.

Sources:
- https://wiki.cancerimagingarchive.net/pages/viewpage.action?pageId=163875825
- https://wiki.cancerimagingarchive.net/display/Public/NBIA+Search+REST+API+Guide

VinDr-CXR and MIMIC-CXR are alternative native DICOM sources requiring credentialed access and agreements. NIH ChestX-ray14 and Indiana University Open-i are useful alternatives in PNG format, but would need a separate ingestion path. No dataset used for any model evaluation may be assumed independent of its training data.

Runtime evidence: downloaded 20 distinct CR studies (197,604,850 bytes). All had provider privacy markers but retained pseudonymous names and private data tags. The collection-specific preparation script removed these fields from separate local copies, preserved original data, and excluded one lateral view. Nineteen frontal files passed Hidden's gate and were ingested; the source files and prepared copies remain ignored. Run python -m scripts.prepare_ricord data/ricord data/ricord-prepared followed by python -m scripts.audit_dicom data/ricord-prepared.
