import json
from pathlib import Path
from typing import Optional, Union
from urllib.parse import urlsplit


def load_sites(path: Optional[Union[str, Path]] = None) -> list[dict[str, str]]:
    sites_path = (
        Path(path)
        if path is not None
        else Path(__file__).resolve().parent.parent / "sites.json"
    )

    if not sites_path.exists():
        raise FileNotFoundError(f"Site db not found: {sites_path}")

    with sites_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("The site db must contain a JSON array.")

    validated: list[dict[str, str]] = []
    seen_names: set[str] = set()
    seen_urls: set[str] = set()
    for index, site in enumerate(data, start=1):
        if not isinstance(site, dict):
            raise ValueError(f"Invalid site entry at position {index}.")

        name = site.get("name")
        url = site.get("url")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Missing site name at position {index}.")
        if not isinstance(url, str) or not url.strip():
            raise ValueError(f"Missing URL for {name}.")
        if "{username}" not in url:
            raise ValueError(f"Username template is missing for {name}.")
        parsed_url = urlsplit(url)
        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            raise ValueError(f"Invalid URL for {name}.")

        name_key = name.strip().lower()
        url_key = url.strip().lower()
        if name_key in seen_names or url_key in seen_urls:
            continue
        seen_names.add(name_key)
        seen_urls.add(url_key)
        validated.append({"name": name.strip(), "url": url.strip()})

    return validated
