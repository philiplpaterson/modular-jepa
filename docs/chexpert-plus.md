# CheXpert Plus on Redivis

[Stanford AIMI CheXpert Plus](https://stanford.redivis.com/datasets/5yyj-1a9f6ap0x)
pairs chest radiographs with radiology reports. [The Python client](../src/modular_jepa/data/chexpert.py)
pins `AIMI` dataset `chexpert_plus:5yyj` to **v1.0**.

## What the tables contain

| Table | Contents |
| --- | --- |
| `df_chexpert_plus_240401` | One row per image, including `path_to_image`, `split`, `deid_patient_id`, `frontal_lateral`, `ap_pa`, full `report` text and extracted sections such as `section_impression` and `section_findings`. |
| `PNG_train`, `PNG_valid` | One row per remote image file with `file_id`, `file_name`, `size`, `added_at` and `md5_hash`. Reading these rows retrieves the index only. |
| `DICOM_train`, `DICOM_valid`, `PNG_compressed`, `DICOM_compressed` | Alternative image formats and archives. The PNG pipeline uses individual files. |
| `CheXpert Labels`, `RadGraph XL Annotations` | Auxiliary annotation files. The report text is already in the metadata table. |

## How to pair an image with text

**Keep the text from the image's own metadata row.** Use `split` to select
the PNG table, remove the matching split prefix from `path_to_image`, and
change the final `.jpg` to `.png`. For example, with synthetic identifiers,

| Field | Value |
| --- | --- |
| Metadata `path_to_image` | `train/patient01/study2/view1_frontal.jpg` |
| `PNG_train.file_name` | `patient01/study2/view1_frontal.png` |
| Study key | `train/patient01/study2` |

The v1.0 audit matched all **223,462** images one-to-one by split and path,
with zero duplicate keys or unmatched rows. Never pair tables by row order.
Use `chexpert.open_image(split, file_name)` to decode one image on demand.
Redivis SDK 0.23 may load the entire split's file index during lookup.

## What the associated text looks like

There is no separate `.txt` file to fetch for each PNG. The metadata row
contains the full report as a multiline string in `report`, alongside
columns for individual sections. A report can describe the entire exam,
including views beyond the single image you selected.

For the frontal image above, a **synthetic** `report` might read as follows.
Actual headings, formatting and section availability vary.

```text
CLINICAL HISTORY: Cough and fever.
COMPARISON: Chest radiograph from two days earlier.
TECHNIQUE: Frontal and lateral chest radiographs.

FINDINGS: A small patchy opacity is present at the right lung base.
No pleural effusion or pneumothorax.

IMPRESSION: New right basilar opacity, possibly pneumonia.
```

The corresponding section columns on that same row might contain the following.

| Column | Example text |
| --- | --- |
| `section_clinical_history` | Cough and fever. |
| `section_comparison` | Chest radiograph from two days earlier. |
| `section_technique` | Frontal and lateral chest radiographs. |
| `section_findings` | A small patchy opacity is present at the right lung base. No pleural effusion or pneumothorax. |
| `section_impression` | New right basilar opacity, possibly pneumonia. |

For the initial image–text pairs, use a nonblank `section_impression`.
Findings describe observations, while the impression summarizes the
radiologist's interpretation. In this example, “new” depends on a prior
exam and cannot be inferred from the current frontal image alone.
Treat null or blank sections as missing text, never as evidence of a normal exam.

## Grouping and coverage

| Audit measure | Train | Valid |
| --- | ---: | ---: |
| Images | 223,228 | 234 |
| Patients | 64,525 | 200 |
| Study directories | 187,511 | 200 |
| Images with nonblank impression | 223,062 | 234 |
| Images with nonblank findings | 59,367 | 74 |
| Studies with a frontal image and nonblank impression on that row | 187,337 | 200 |

- Group views by the full parent directory. Study numbers repeat across patients, and `patient_report_date_order` can vary within a directory.
- Multiple views can have different text. In 5,462 training and 2 validation directories, nonblank impressions differed after trimming. This alone does not establish clinical disagreement.
- Preserve the official splits. They share no `deid_patient_id` values. Group any further partitions by that identifier.

## Reproduce the audit

Run `uv run scripts/explore_pairs.py --summary` for [server-side counts](../scripts/pair-audit.sql)
or `uv run scripts/explore_pairs.py` for the validation join in memory. Use an approved
environment and follow the dataset's export restrictions. Keep credentials,
reports, images, identifiers and derived manifests out of Git.
