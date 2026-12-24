import contextlib
import io
import json
import sys
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import main


class BatchCheckTests(unittest.TestCase):
    def test_scans_positional_and_file_usernames_to_separate_reports(self) -> None:
        sites = [{"name": "Example", "url": "https://example.com/{username}"}]
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            usernames_file = root / "usernames.txt"
            usernames_file.write_text(
                "alice\n\n# skip this line\nbob\nalice\n",
                encoding="utf-8",
            )
            output_dir = root / "reports"
            output = io.StringIO()

            def check_site(site, username, timeout, host_delay):
                return {
                    "site": site["name"],
                    "url": site["url"].replace("{username}", username),
                    "status": "POSSIBLE",
                }

            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "dragonseek",
                        "carol",
                        "--usernames-file",
                        str(usernames_file),
                        "--output",
                        str(output_dir),
                        "--format",
                        "json",
                        "--color",
                        "never",
                    ],
                ),
                patch.object(main, "load_sites", return_value=sites),
                patch("dragonseek.checker.check", side_effect=check_site) as check_mock,
                contextlib.redirect_stdout(output),
            ):
                main.main()

            self.assertEqual(
                [call.args[1] for call in check_mock.call_args_list],
                ["carol", "alice", "bob"],
            )
            reports = sorted(output_dir.glob("*.json"))
            self.assertEqual(len(reports), 3)
            self.assertEqual(
                {
                    json.loads(report.read_text(encoding="utf-8"))[0]["url"]
                    for report in reports
                },
                {
                    "https://example.com/carol",
                    "https://example.com/alice",
                    "https://example.com/bob",
                },
            )
            self.assertIn("[POSSIBLE", output.getvalue())
            self.assertIn(
                "Batch complete: 3 usernames checked; 3 possible profiles found.",
                output.getvalue(),
            )

    def test_prints_completed_sites_immediately_and_keeps_report_order(self) -> None:
        sites = [
            {"name": "Slow site", "url": "https://slow.example/{username}"},
            {"name": "Fast site", "url": "https://fast.example/{username}"},
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir) / "reports"
            output = io.StringIO()

            def check_site(site, username, timeout, host_delay):
                time.sleep(0.15 if site["name"] == "Slow site" else 0.02)
                return {
                    "site": site["name"],
                    "url": site["url"].replace("{username}", username),
                    "status": "POSSIBLE",
                }

            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "dragonseek",
                        "alice",
                        "--workers",
                        "2",
                        "--output",
                        str(output_dir),
                        "--format",
                        "json",
                        "--color",
                        "never",
                    ],
                ),
                patch.object(main, "load_sites", return_value=sites),
                patch("dragonseek.checker.check", side_effect=check_site),
                contextlib.redirect_stdout(output),
            ):
                main.main()

            text = output.getvalue()
            self.assertLess(text.index("Fast site"), text.index("Slow site"))
            report = next(output_dir.glob("*.json"))
            self.assertEqual(
                [item["site"] for item in json.loads(report.read_text(encoding="utf-8"))],
                ["Slow site", "Fast site"],
            )

    def test_does_not_overwrite_reports_for_sanitized_name_collisions(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch("dragonseek.exporters.datetime") as datetime_mock:
                datetime_mock.now.return_value.strftime.return_value = "20261224_000000"
                first = main.export([], ".", "json", temp_dir)
                second = main.export([], "_", "json", temp_dir)

            self.assertNotEqual(first, second)
            self.assertEqual(second.stem, "username_20261224_000000_2")
            self.assertTrue(first.exists())
            self.assertTrue(second.exists())


if __name__ == "__main__":
    unittest.main()
