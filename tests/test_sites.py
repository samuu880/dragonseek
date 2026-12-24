import json
import unittest
from pathlib import Path

from dragonseek.sites import load_sites


class SiteDatabaseTests(unittest.TestCase):
    def test_site_database_has_unique_names_and_url_templates(self) -> None:
        path = Path(__file__).resolve().parent.parent / "sites.json"
        sites = json.loads(path.read_text(encoding="utf-8"))

        names = [site["name"].strip().casefold() for site in sites]
        urls = [site["url"].strip().casefold() for site in sites]

        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(urls), len(set(urls)))
        self.assertTrue(all("{username}" in url for url in urls))
        self.assertEqual(len(load_sites(path)), len(sites))


if __name__ == "__main__":
    unittest.main()
