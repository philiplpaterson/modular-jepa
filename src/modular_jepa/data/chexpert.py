"""Read CheXpert Plus v1.0 through the Redivis SDK."""

from typing import Literal

import redivis
from PIL import Image

dataset = redivis.organization("AIMI").dataset("chexpert_plus:5yyj", version="1.0")
REPORTS = "df_chexpert_plus_240401"
PNG = {"train": "png_train", "valid": "png_valid"}


def list_tables() -> list[str]:
    return [table.name for table in dataset.list_tables()]


def get_schema(table: str) -> list[str]:
    return [column.name for column in dataset.table(table).list_variables()]


def sample_metadata(limit: int = 100):
    if limit < 1:
        raise ValueError("limit must be positive")
    return dataset.table(REPORTS).to_pandas_dataframe(
        max_results=limit,
        variables=[
            "path_to_image",
            "frontal_lateral",
            "ap_pa",
            "section_impression",
            "split",
        ],
    )


def open_image(
    split: Literal["train", "valid"], file_name: str | None = None
) -> Image.Image:
    """Decode an exact PNG index path, or the first file for a connectivity check."""
    table = dataset.table(PNG[split])
    if file_name is None:
        files = table.to_pandas_dataframe(max_results=1, variables=["file_name"])
        if files.empty:
            raise LookupError(f"No files in {PNG[split]}")
        file_name = files.iloc[0]["file_name"]

    with table.file(file_name).open("rb") as stream, Image.open(stream) as image:
        return image.copy()
