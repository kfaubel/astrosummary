from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from astrosummary import SummaryRow, collect_summary_rows, extract_frame_info, format_table


class AstroSummaryTests(unittest.TestCase):
    def test_extract_frame_info_parses_expected_filename(self) -> None:
        info = extract_frame_info(
            "2026-06-10_03-01-05_L_RMS_7.78_HFR_1.84_ECC_0.77_FWHM_5.78_Stars_479_100_120.00s_-10.00C_0202.fits"
        )

        self.assertEqual(info, ("2026-06-10", "L", 120.0))

    def test_collect_summary_rows_aggregates_by_filter_and_date(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            light_dir = root / "Data" / "NIGHT_2026-06-21" / "LIGHT"
            light_dir.mkdir(parents=True)

            files = [
                "2026-06-10_03-01-05_L_RMS_7.78_HFR_1.84_ECC_0.77_FWHM_5.78_Stars_479_100_120.00s_-10.00C_0202.fits",
                "2026-06-10_03-02-05_L_RMS_7.78_HFR_1.84_ECC_0.77_FWHM_5.78_Stars_479_100_120.00s_-10.00C_0203.fits",
                "2026-06-11_03-01-05_L_RMS_7.78_HFR_1.84_ECC_0.77_FWHM_5.78_Stars_479_100_180.00s_-10.00C_0204.fits",
                "2026-06-10_03-01-05_R_RMS_7.78_HFR_1.84_ECC_0.77_FWHM_5.78_Stars_479_100_60.00s_-10.00C_0205.fits",
                "bad_name.fits",
            ]

            for filename in files:
                (light_dir / filename).write_text("", encoding="utf-8")

            rows = collect_summary_rows(root)

        self.assertEqual(len(rows), 5)

        self.assertEqual(rows[0].filter_name, "L")
        self.assertEqual(rows[0].date, "2026-06-10")
        self.assertEqual(rows[0].file_count, 2)
        self.assertEqual(rows[0].total_exposure_minutes, 4.0)

        self.assertEqual(rows[1].filter_name, "L")
        self.assertEqual(rows[1].date, "2026-06-11")
        self.assertEqual(rows[1].file_count, 1)
        self.assertEqual(rows[1].total_exposure_minutes, 3.0)

        self.assertEqual(rows[2].filter_name, "L")
        self.assertEqual(rows[2].date, "Total")
        self.assertEqual(rows[2].file_count, 3)
        self.assertEqual(rows[2].total_exposure_minutes, 7.0)

        self.assertEqual(rows[3].filter_name, "R")
        self.assertEqual(rows[3].date, "2026-06-10")
        self.assertEqual(rows[3].file_count, 1)
        self.assertEqual(rows[3].total_exposure_minutes, 1.0)

        self.assertEqual(rows[4].filter_name, "R")
        self.assertEqual(rows[4].date, "Total")
        self.assertEqual(rows[4].file_count, 1)
        self.assertEqual(rows[4].total_exposure_minutes, 1.0)

    def test_format_table_renders_expected_columns(self) -> None:
        table = format_table(
            [
                SummaryRow("L", "2026-06-10", 2, 4.0),
                SummaryRow("L", "Total", 2, 4.0),
                SummaryRow("R", "2026-06-10", 1, 1.0),
                SummaryRow("R", "Total", 1, 1.0),
            ]
        )

        self.assertIn("Filter", table)
        self.assertIn("Total", table)
        self.assertIn(" 4", table)
        self.assertIn("Grand Total", table)
        self.assertGreaterEqual(table.count("-+-"), 3)

        total_line = next(line for line in table.splitlines() if "L" in line and "Total" in line)
        self.assertRegex(total_line, r"\|\s+Total\s+\|")


if __name__ == "__main__":
    unittest.main()