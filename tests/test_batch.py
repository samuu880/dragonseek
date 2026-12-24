import contextlib
import io
import json
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import main
from dragonseek import checker
from dragonseek.checker import MAX_WORKERS, check_many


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
                sorted(call.args[1] for call in check_mock.call_args_list),
                ["alice", "bob", "carol"],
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

    def test_checks_multiple_usernames_with_one_bounded_worker_pool(self) -> None:
        sites = [
            {"name": f"Site {index}", "url": f"https://site{index}.example/{{username}}"}
            for index in range(3)
        ]
        lock = threading.Lock()
        active_workers = 0
        peak_workers = 0
        active_by_username: dict[str, int] = {}
        peak_usernames = 0

        def check_site(site, username, timeout, host_delay):
            nonlocal active_workers, peak_workers, peak_usernames
            with lock:
                active_workers += 1
                peak_workers = max(peak_workers, active_workers)
                active_by_username[username] = active_by_username.get(username, 0) + 1
                peak_usernames = max(peak_usernames, len(active_by_username))
            time.sleep(0.05)
            with lock:
                active_workers -= 1
                active_by_username[username] -= 1
                if not active_by_username[username]:
                    del active_by_username[username]
            return {
                "site": site["name"],
                "url": site["url"].replace("{username}", username),
                "status": "POSSIBLE",
            }

        with patch("dragonseek.checker.check", side_effect=check_site):
            results = list(
                check_many(
                    sites,
                    ["alice", "bob"],
                    workers=2,
                )
            )

        self.assertGreater(peak_workers, 1)
        self.assertLessEqual(peak_workers, 2)
        self.assertEqual(peak_usernames, 2)
        self.assertEqual(
            {
                username: [item["site"] for item in user_results]
                for username, user_results in results
            },
            {
                "alice": ["Site 0", "Site 1", "Site 2"],
                "bob": ["Site 0", "Site 1", "Site 2"],
            },
        )

        with self.assertRaisesRegex(ValueError, f"cannot exceed {MAX_WORKERS}"):
            list(check_many(sites, ["alice"], workers=MAX_WORKERS + 1))

    def test_keeps_host_delay_when_usernames_run_concurrently(self) -> None:
        class Response:
            status_code = 200

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

        class Session:
            def get(self, url, **kwargs):
                return Response()

        clock = [100.0]
        delays = []

        def sleep(delay):
            delays.append(delay)
            clock[0] += delay

        site = {"name": "Example", "url": "https://shared.example/{username}"}
        with (
            patch.object(checker, "_host_locks", {}),
            patch.object(checker, "_host_last_request", {}),
            patch.object(checker, "_session", return_value=Session()),
            patch.object(checker, "monotonic", side_effect=lambda: clock[0]),
            patch.object(checker, "sleep", side_effect=sleep),
        ):
            results = list(check_many([site], ["alice", "bob", "carol"], workers=3))

        self.assertEqual(delays, [1.0, 1.0])
        self.assertEqual(len(results), 3)

    def test_empty_site_list_returns_an_empty_result_for_each_username(self) -> None:
        self.assertEqual(
            list(check_many([], ["alice", "bob"])),
            [("alice", []), ("bob", [])],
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
