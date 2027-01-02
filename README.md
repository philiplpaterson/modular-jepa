# modular-jepa
Research on paired chest radiographs and radiology reports. See the
[CheXpert Plus dataset guide](docs/chexpert-plus.md) for the verified mapping.

## Repository layout

- `src/modular_jepa/data/` contains the Redivis client and image–report pairing functions.
- `scripts/` contains the connectivity check, exploration scripts and SQL audit.
- `tests/` contains offline tests and an opt-in live test.
- `docs/` contains the dataset guide and project plan.

Run `uv sync` from the repository root to install the package for local development.

## CheXpert Plus access

Use Python 3.14 and uv. Run `uv run scripts/check_redivis.py` to list tables and inspect the
report and PNG schemas for AIMI CheXpert Plus v1.0. On first access, follow
the SDK's browser sign-in prompt. For unattended runs, supply
`REDIVIS_API_TOKEN` through your environment.

Only run the following in an environment approved for reading the data.
The check prints dimensions and mode without displaying reports or images.

```sh
uv run scripts/check_redivis.py --sample --image valid
```

`--sample` reads up to 100 rows. Use `--image train` for a training image.
Redivis 0.23 loads the split's file index for a path lookup, so start with
the smaller validation split. Only one image is decoded. No archives are needed.

```python
from modular_jepa.data import chexpert

rows = chexpert.sample_metadata(10)
with chexpert.open_image("valid") as image:
    print(image.size)
```

Pass an exact PNG index `file_name` as the second argument to open a specific
image. The sample and default image are independent. Use the pairing audit below to find the corresponding report.

Run offline tests with `uv run python -m unittest discover -s tests`.
Prefix that command with `REDIVIS_LIVE=1` to also read one metadata row and
one validation image. Keep credentials, clinical data and derivatives out of Git.

## How images relate to reports

In an approved environment, run `uv run scripts/explore_pairs.py`. This reads validation
metadata and filenames only. It prints aggregate diagnostics and masked path
patterns. It does not fetch pixels or save rows. Each input is capped at 501
rows and the check stops above 500 to avoid analyzing a truncated result.

Run `uv run scripts/explore_pairs.py --summary` to check both complete splits on
Redivis. Only aggregate counts come back. The v1.0 audit verified a unique
match for every row using the official split and exact PNG filename with
its final extension changed to .jpg. Here is a synthetic example.

- Report row, `valid/patient01/study2/view1_frontal.jpg`
- PNG index, `patient01/study2/view1_frontal.png`
- Image key, `valid/patient01/study2/view1_frontal`
- Study key, `valid/patient01/study2`

Keep each image paired with its own metadata row. Different views in the
same study directory sometimes have different impressions. For one frontal
image per study, filter to frontal rows with nonblank impressions, sort
by image_key and take the first row per study_id. The summary also counts
how many such studies have only one distinct nonblank impression across
all views. Text differences alone do not establish clinical disagreement.

The split comes from the filtered metadata and the selected PNG table.
The parser checks explicit split directories and keeps the patient, study
and view intact. It discards unrecognized paths and excludes every occurrence
of a duplicated key on either side. Only unique keys on both sides match.
The original file_name remains available for Redivis.

Compare both row counts and matched_images with the expected 234 validation
images. Investigate any unmatched rows, unexpected patterns and view conflicts
before using the pairs. Check images_with_text separately for each section.
A frontal and a lateral image in one study can share the same report.
studies_with_different_texts counts studies where matched views have distinct
nonblank text after trimming. Inspect those cases before selecting one report
per study. Neither identical text nor patient_report_date_order is a join key.

To inspect a matched row privately in Python after reviewing the diagnostics,
use the filename and text from that same row.

```python
from modular_jepa.data.pairs import explore_validation
from modular_jepa.data import chexpert

pairs, stats = explore_validation()
if not pairs.empty:
    row = pairs.iloc[0]
    report = row["report"]
    with chexpert.open_image("valid", row["file_name"]) as image:
        print(image.size)
```
