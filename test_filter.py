import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
from filter_chembl import curate, download


class TestFilter(unittest.TestCase):
    def setUp(self):
        self.raw = pd.read_csv("examples/demo.csv", sep=";")

    def test_demo(self):
        clean, groups = curate(self.raw)
        self.assertEqual(len(clean), 4)
        expected = pd.read_csv("examples/expected_summary.csv")
        pd.testing.assert_frame_equal(groups.astype({"activity_class": str}), expected,
                                      check_dtype=False)

    def test_endpoint(self):
        _, groups = curate(self.raw, "Ki")
        self.assertAlmostEqual(groups.pKi.iloc[0], 8.30103, places=5)

    def test_invalid_values(self):
        rows = self.raw.iloc[:3].copy()
        rows["Standard Value"] = ["inf", "-1", "unknown"]
        self.assertTrue(curate(rows)[0].empty)

    def test_api_format(self):
        client = MagicMock()
        query = client.new_client.activity.filter
        query.return_value.only.return_value = [dict(
            molecule_chembl_id="M", canonical_smiles="CC", target_chembl_id="T",
            assay_chembl_id="A", standard_type="Kd", standard_value="10",
            standard_relation="=", standard_units="nM", data_validity_comment=None)]
        with patch.dict("sys.modules", {"chembl_webresource_client.new_client": client}):
            _, groups = curate(download("T", "Kd"), "Kd")
        self.assertEqual(groups.pKd.iloc[0], 8)
