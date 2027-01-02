import os
import unittest
from io import BytesIO
from unittest.mock import patch

import pandas as pd
from PIL import Image

from modular_jepa.data import chexpert


@patch("modular_jepa.data.chexpert.dataset")
class AccessTests(unittest.TestCase):
    def test_bounded_metadata(self, dataset):
        with self.assertRaises(ValueError):
            chexpert.sample_metadata(0)
        dataset.table.assert_not_called()
        chexpert.sample_metadata(3)
        dataset.table.assert_called_once_with(chexpert.REPORTS)
        read = dataset.table.return_value.to_pandas_dataframe
        self.assertEqual(read.call_args.kwargs["max_results"], 3)

    def test_image(self, dataset):
        table = dataset.table.return_value
        table.to_pandas_dataframe.return_value = pd.DataFrame({"file_name": ["a.png"]})
        stream = BytesIO()
        Image.new("L", (3, 2), 42).save(stream, "PNG")
        stream.seek(0)
        table.file.return_value.open.return_value = stream

        image = chexpert.open_image("valid")
        dataset.table.assert_called_once_with("png_valid")
        table.to_pandas_dataframe.assert_called_once_with(max_results=1, variables=["file_name"])
        table.file.assert_called_once_with("a.png")
        self.assertTrue(stream.closed)
        self.assertEqual(image.getpixel((0, 0)), 42)

    def test_missing_file_does_not_substitute_another(self, dataset):
        table = dataset.table.return_value
        table.file.side_effect = FileNotFoundError
        with self.assertRaises(FileNotFoundError):
            chexpert.open_image("train", "missing.png")
        table.to_pandas_dataframe.assert_not_called()
        table.file.assert_called_once_with("missing.png")


@unittest.skipUnless(os.getenv("REDIVIS_LIVE") == "1", "requires approved Redivis access")
class LiveTests(unittest.TestCase):
    def test_remote_access(self):
        self.assertEqual(len(chexpert.sample_metadata(1)), 1)
        with chexpert.open_image("valid") as image:
            self.assertGreater(min(image.size), 0)
