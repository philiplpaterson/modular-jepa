import unittest
from unittest.mock import patch

import pandas as pd

from modular_jepa.data.pairs import align, explore_validation, image_key


def metadata(paths):
    return pd.DataFrame({
        "path_to_image": paths,
        "report": "shared report",
        "frontal_lateral": "Frontal",
        "section_findings": None,
        "section_impression": "  ",
    })


class PairTests(unittest.TestCase):
    def test_two_views_reversed_file_order(self):
        base = "valid/patient01/study2/"
        reports = metadata([base + "view1_frontal.jpg", base + "view2_lateral.jpg"])
        reports.loc[0, "section_impression"] = "first"
        reports.loc[1, "section_impression"] = "second"
        files = pd.DataFrame({"file_name": [
            "PNG/" + base + "view2_lateral.png",
            r"patient01\study2\view1_frontal.PNG",
        ]})
        pairs, stats = align(reports, files, "valid")
        self.assertEqual(pairs.iloc[0].file_name, files.iloc[1].file_name)
        self.assertEqual(stats["matched_images"], 2)
        self.assertEqual(stats["multiple_view_studies"], 1)
        self.assertEqual(stats["view_mismatch_or_missing"], 1)
        self.assertNotIn("patient01", str(stats))
        self.assertEqual(stats["report"]["studies_with_different_texts"], 0)
        self.assertEqual(stats["section_impression"]["studies_with_different_texts"], 1)

    def test_ambiguous_and_missing_keys_never_match(self):
        a = "patient1/study1/view1_frontal.jpg"
        b = "patient2/study1/view1_frontal.png"
        reports = metadata([a, a, b, None])
        files = pd.DataFrame({"file_name": [a, b, b, "unknown"]})
        pairs, stats = align(reports, files, "valid")
        self.assertTrue(pairs.empty)
        self.assertEqual(stats["file_name"]["duplicate_key_rows"], 2)
        self.assertEqual(stats["unique_files_without_unique_metadata"], 1)
        self.assertIsNone(image_key("train/" + a, "valid"))

    @patch("modular_jepa.data.chexpert.dataset")
    def test_validation_query(self, dataset):
        path = "valid/patient1/study2/view1_frontal"
        dataset.query.return_value.to_pandas_dataframe.return_value = metadata([path + ".jpg"]).convert_dtypes(dtype_backend="pyarrow")
        dataset.table.return_value.to_pandas_dataframe.return_value = pd.DataFrame(
            {"file_name": [path + ".png"]}
        )
        _, stats = explore_validation()
        self.assertEqual(stats["matched_images"], 1)
        self.assertEqual(stats["section_impression"]["images_with_text"], 0)
        dataset.table.assert_called_once_with("png_valid")
