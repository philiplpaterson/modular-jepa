"""Audit CheXpert Plus validation image/report associations in memory."""

import re

import pandas as pd

from . import chexpert


def path_shape(path: str) -> str:
    """Show filename conventions without exposing identifiers or arbitrary text."""
    if not isinstance(path, str):
        return "<missing>"
    path = re.sub(r"\d+", "#", path.lower().replace("\\", "/"))
    allowed = {"train", "valid", "validation", "patient", "study", "view",
               "frontal", "lateral", "jpg", "jpeg", "png"}
    return re.sub(r"[^/_.#-]+", lambda m: m[0] if m[0] in allowed else "*", path)


def image_key(path: str, split: str) -> str | None:
    """Candidate key preserving patient, study, view number and orientation."""
    if not isinstance(path, str):
        return None
    path = path.strip().lower().replace("\\", "/")
    match = re.search(
        r"(?:^|/)(patient\d+)/(study\d+)/(view\d+_(?:frontal|lateral))\.(?:jpe?g|png)$",
        path,
    )
    if not match:
        return None
    for part in path.split("/"):
        if part in {"train", "valid", "validation", "test"}:
            if ("valid" if part == "validation" else part) != split:
                return None
    return "/".join((split, *match.groups()))


def align(reports: pd.DataFrame, files: pd.DataFrame, split: str):
    """Return unambiguous image matches and aggregate diagnostics."""
    stats = {}
    unique = []
    for frame, column in [(reports, "path_to_image"), (files, "file_name")]:
        keys = frame[column].map(lambda path: image_key(path, split)).astype("string")
        duplicate = keys.notna() & keys.duplicated(keep=False)
        stats[column] = {
            "rows": len(frame),
            "common_patterns": frame[column].map(path_shape).value_counts().head(5).to_dict(),
            "unrecognized_or_wrong_split": int(keys.isna().sum()),
            "duplicate_key_rows": int(duplicate.sum()),
        }
        unique.append(frame.assign(image_key=keys)[keys.notna() & ~duplicate])

    matches = unique[0].merge(unique[1], on="image_key", validate="one_to_one")
    stats["unique_metadata_without_unique_file"] = len(unique[0]) - len(matches)
    stats["unique_files_without_unique_metadata"] = len(unique[1]) - len(matches)
    matches["study_id"] = matches["image_key"].map(lambda key: key.rsplit("/", 1)[0])
    stats["matched_images"] = len(matches)
    orientation = matches["image_key"].str.rsplit("_", n=1).str[-1]
    declared = matches["frontal_lateral"].astype("string").str.strip().str.lower()
    stats["view_mismatch_or_missing"] = int((orientation != declared).fillna(True).sum())
    studies = matches.groupby("study_id")
    stats["matched_studies"] = studies.ngroups
    stats["multiple_view_studies"] = int((studies.size() > 1).sum())
    for column in ["report", "section_findings", "section_impression"]:
        text = matches[column].astype("string").str.strip().replace("", pd.NA)
        stats[column] = {
            "images_with_text": int(text.count()),
            "studies_with_different_texts": int(
                (text.groupby(matches["study_id"]).nunique() > 1).sum()
            ),
        }
    return matches, stats


def explore_validation():
    # Filter on Redivis so we don't pull all training reports into memory.
    reports = chexpert.dataset.query(f"""
        SELECT path_to_image, split, frontal_lateral, report,
               section_findings, section_impression
        FROM {chexpert.REPORTS}
        WHERE LOWER(TRIM(split)) IN ('valid', 'validation', 'val')
        LIMIT 501
    """).to_pandas_dataframe(max_results=501, progress=False)
    files = chexpert.dataset.table(chexpert.PNG["valid"]).to_pandas_dataframe(
        variables=["file_name"], max_results=501, progress=False
    )
    if max(len(files), len(reports)) > 500:
        raise ValueError("Unexpected validation size. Check split labels before joining.")
    if reports.empty or files.empty:
        raise ValueError("Empty validation input. Inspect split labels and PNG_valid.")
    return align(reports, files, "valid")
