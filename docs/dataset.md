# Dataset selection

VinDr-CXR version 1.0.0 contains de-identified chest radiographs in DICOM. Access requires a PhysioNet credentialed account, training and signed data use agreement. See https://physionet.org/content/vindr-cxr/1.0.0/.

Acquire a small authorized subset through the dataset portal, retain its original provenance and restrict local access. The replay service requires explicit DICOM privacy markers and blank identifying fields. Independently inspect private tags and pixel annotations. Some datasets require preprocessing before satisfying this conservative gate. Do not set privacy markers without actually verifying the underlying data.

CI can generate synthetic DICOM fixtures with python -m scripts.synthetic_dicom data/synthetic --count 3. These are geometric pixel arrays with no medical content.

No real dataset was downloaded during foundation development.
