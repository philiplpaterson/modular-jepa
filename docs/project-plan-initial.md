# Project Context: Radiology VL-JEPA — CheXpert Plus Data Pipeline

## Research objective

I am developing a machine learning research project investigating cross-modal representation learning and modularity using Joint Embedding Predictive Architectures (JEPA) applied to paired chest X-ray images and radiology reports.

The longer-term research objectives include:

- Investigating how much semantic information can be predicted across image and text embedding spaces.
- Exploring whether independently trained modality encoders can be connected through learned latent predictors.
- Evaluating shared versus modality-specific clinical information.
- Experimenting with JEPA-style objectives informed by I-JEPA and LeJEPA.

This project should demonstrate rigorous ML research and research engineering practices. However, the immediate task is **dataset access, exploration, preprocessing, and implementation of the data loading infrastructure**, not model training.

## Dataset access

I have received approval to access Stanford AIMI's CheXpert Plus dataset through Redivis.

Resources:

- Dataset: https://stanford.redivis.com/datasets/5yyj-1a9f6ap0x?v=next
- Dataset paper: https://arxiv.org/abs/2405.19538
- Official repository: https://github.com/Stanford-AIMI/chexpert-plus
- Redivis Python SDK: https://docs.redivis.com/api/client-libraries/redivis-python
- SDK authentication: https://docs.redivis.com/api/client-libraries/redivis-python/getting-started
- Working with image files: https://docs.redivis.com/api/client-libraries/redivis-python/examples/working-with-non-tabular-files

I have already created a Redivis workflow named `chexpert-access` containing CheXpert Plus v1.0 and successfully loaded its report metadata into a remote Python notebook.

I now want to move development into this local repository using the Redivis Python SDK.

## Infrastructure constraints

- My personal computer has only approximately 15 GB of available disk space.
- Do not download the entire dataset or any large image archives.
- Use remote file access, lazy loading, bounded caching, and small configurable subsets.
- The eventual training environment will likely be a remote GPU instance or Redivis GPU notebook.
- The data loading infrastructure should be portable between local and remote environments.
- Avoid unnecessary dependencies and excessive disk consumption.
- Respect the dataset's research-use agreement and export restrictions. Verify that external API access is permitted before transferring data.
- Never commit credentials, clinical reports, images, patient identifiers, or restricted dataset derivatives to Git.

## Available Redivis tables

| Table | Rows | Description |
|---|---:|---|
| `df_chexpert_plus_240401` | 223,462 | Image paths, reports, patient and study metadata |
| `PNG_train` | 223,228 | Individual training PNG files |
| `PNG_valid` | 234 | Individual validation PNG files |
| `CheXpert Labels` | 3 | Pathology annotation files |
| `RadGraph XL Annotations` | 2 | Graph annotation files |
| `PNG_compressed` | 5 | Compressed image archives |
| `DICOM_train` | 210,740 | Individual DICOM training files |
| `DICOM_valid` | 229 | Individual DICOM validation files |
| `DICOM_compressed` | 18 | Compressed DICOM archives |

The PNG and DICOM tables are file index tables referencing remotely stored images.

Initially, focus on `df_chexpert_plus_240401`, `PNG_train`, and `PNG_valid`. The pathology annotations will later be useful for downstream evaluation.

Avoid the compressed archives and DICOM images for the initial experiments.

## Confirmed metadata schema

The report metadata table has shape `(223462, 27)`.

The following columns have been verified:

```python
[
    "path_to_image",
    "path_to_dcm",
    "frontal_lateral",
    "ap_pa",
    "deid_patient_id",
    "patient_report_date_order",
    "report",
    "section_narrative",
    "section_clinical_history",
    "section_history",
    "section_comparison",
    "section_technique",
    "section_procedure_comments",
    "section_findings",
    "section_impression",
    "section_end_of_impression",
    "section_summary",
    "section_accession_number",
    "age",
    "sex",
    "race",
    "ethnicity",
    "interpreter_needed",
    "insurance_type",
    "recent_bmi",
    "deceased",
    "split",
]
```

Example image path structure (illustrative identifiers):

```text
train/patient12345/study1/view1_frontal.jpg
train/patient12345/study2/view2_frontal.jpg
train/patient12345/study2/view3_lateral.jpg
```

Corresponding DICOM paths have the `.dcm` extension.

Important characteristics:

- Each metadata row corresponds to an image.
- A patient may have multiple studies.
- A study may have multiple images, including frontal and lateral views.
- Reports may describe multiple images within a study.
- `frontal_lateral` contains values such as `Frontal` and `Lateral`.
- `ap_pa` contains values such as `AP`, `PA`, and missing values.
- Patient identifiers are available through `deid_patient_id`.
- Study identifiers can be derived from the image path, retaining the patient identifier.
- Do not assume `patient_report_date_order` uniquely identifies a study. Preliminary inspection showed different values within the same apparent study directory.

The actual PNG file index schema and filename format have not yet been inspected. Investigate these before implementing the image–report join.

## Redivis API workflow

The official Python SDK can be installed with:

```bash
pip install redivis
```

An initial connection attempt can use:

```python
import redivis

dataset = redivis.organization("stanford").dataset(
    "chexpert_plus"
)

tables = dataset.list_tables()
```

This organization/dataset name combination has not yet been tested locally.

Interactive authentication should use the SDK's OAuth flow. For unattended jobs, the SDK supports the `REDIVIS_API_TOKEN` environment variable.

The following table reference was confirmed inside the Redivis notebook:

```python
redivis.table("df_chexpert_plus_240401:bavj")
```

Outside the notebook, use a fully qualified table reference or the organization/dataset SDK interface.

The exact qualified reference can be obtained inside the existing notebook:

```python
table = redivis.table("df_chexpert_plus_240401:bavj")
table.get()
print(table.properties["qualifiedReference"])
```

The SDK supports bounded metadata retrieval:

```python
df = reports_table.to_pandas_dataframe(
    max_results=100
)
```

And individual remote image retrieval:

```python
from PIL import Image

image_file = images_table.list_files(
    max_results=1
)[0]

with image_file.open() as stream:
    image = Image.open(stream).copy()
```

These SDK patterns have been checked against Redivis documentation, but individual PNG retrieval has not yet been tested against my authorized dataset.

## Immediate implementation tasks

### Stage 1: Establish connectivity

- Inspect the existing repository structure, dependencies, and project instructions.
- Install or configure the Redivis Python SDK using the project's existing dependency management conventions.
- Establish authenticated access from the local environment.
- Enumerate available tables.
- Retrieve a small metadata sample.
- Retrieve and decode one PNG image.
- If authentication requires manual interaction, provide me with the necessary instructions.
- If external data access is restricted, stop and explain the restriction rather than attempting to bypass it.

### Stage 2: Dataset exploration

Investigate:

- Image file index columns and filename conventions.
- How report metadata paths correspond to PNG filenames.
- Report section coverage and text length distributions.
- Number of unique patients and studies.
- Frontal versus lateral image distribution.
- AP versus PA distribution.
- Number of images per study.
- Image dimensions, pixel format, and sampled file sizes.
- Duplicate records, missing reports, and unmatched images.
- Official training and validation split characteristics.

Produce reproducible exploration code and useful aggregate statistics without committing restricted data.

### Stage 3: Construct a paired dataset manifest

Build a reproducible manifest associating each eligible image with its corresponding report and metadata.

Suggested manifest fields:

```python
[
    "file_id",
    "image_path",
    "patient_id",
    "study_id",
    "split",
    "view",
    "ap_pa",
    "report",
    "findings",
    "impression",
]
```

Implementation requirements:

- Normalize paths where necessary.
- Verify joins rather than assuming that replacing `.jpg` with `.png` is sufficient.
- Validate join cardinality and account for unmatched and duplicate records.
- Preserve patient and study grouping.
- Make filtering and sampling deterministic.
- Preserve the official validation split.
- Prevent patient overlap across any newly constructed training, validation, and test partitions.

### Stage 4: Implement the PyTorch dataset

Implement a clean, reusable `CheXpertPlusDataset` compatible with `torch.utils.data.Dataset` and `DataLoader`.

It should support:

- Lazy retrieval of remote images.
- Optional bounded local caching.
- Configurable image resolution and preprocessing.
- Configurable report section selection.
- Deterministic subset selection.
- Robust handling of corrupt or unavailable image files without silently changing the image–report pairing.
- Compatibility with local and remote training.
- Configurable concurrency, with appropriate consideration of SDK authentication and multiprocessing behavior.

Keep model-specific tokenization and image normalization configurable rather than tightly coupling the dataset to a particular encoder.

### Stage 5: Initial experimental subsets

Provide configurable dataset sizes for:

| Dataset size | Purpose |
|---|---|
| 100 pairs | Smoke tests |
| 1,000 pairs | Pipeline debugging |
| 5,000 pairs | Proof-of-concept experiments |
| 20,000 pairs | Initial research experiments |
| Full dataset | Later scaling experiments |

For the initial controlled image–text experiments, use one frontal image per study and nonempty impression text. Keep this configurable because later experiments may require multiple views and different report sections.

Do not automatically materialize the larger subsets locally.

## Future research considerations

The data pipeline should support later experiments examining:

- Image-to-text latent prediction.
- Text-to-image latent prediction.
- Frozen unimodal encoders connected through learned predictors.
- Jointly trained cross-modal encoders using JEPA-style objectives.
- Findings versus impression versus clinical history predictability.
- Cross-modal information transfer.
- Representation quality through downstream pathology classification.
- Modality-specific and shared information.
- Representation collapse diagnostics.
- Multi-view study representations.

Clinical history and comparison sections can contain information unavailable from the corresponding image. This is particularly relevant when investigating the limits of cross-modal predictability.

Do not implement these models yet, but avoid architectural decisions that needlessly constrain these experiments.

## Engineering expectations

- Prefer simple, modular, research-oriented Python code.
- Use type hints and configuration where appropriate.
- Include tests for path normalization, image–report alignment, filtering, deterministic sampling, and patient-disjoint splits.
- Unit tests should use synthetic fixtures where possible rather than requiring restricted dataset access.
- Include a small authenticated integration test for remote retrieval.
- Document setup, authentication, usage, and data access requirements.
- Keep code, configurations, and experiment metadata version controlled.
- Avoid overengineering or creating an unnecessarily elaborate infrastructure platform.

Start by inspecting the repository and establishing Redivis connectivity. Then proceed incrementally, verifying each stage before implementing the next. Explain important design decisions and any assumptions rather than silently making them.
