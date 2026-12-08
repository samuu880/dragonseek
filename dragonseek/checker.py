
import requests
from concurrent.futures import ThreadPoolExecutor

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
}

def check(site, username, timeout=8):
    name = site.get("name", "Unknown")
    url = site.get("url", "").replace("{username}", username)

    if not url.startswith(("https://", "http://")):
        return {
            "site": name,
            "url": url,
            "status": "UNKNOWN"
        }

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=timeout,
            allow_redirects=True
        )

        if response.status_code == 404:
            status = "NOT_FOUND"
        elif response.status_code in (200, 301, 302):
            status = "POSSIBLE"
        else:
            status = "UNKNOWN"

    except requests.RequestException:
        status = "UNKNOWN"

    return {
        "site": name,
        "url": url,
        "status": status
    }


def check_all(sites, username, timeout=8, workers=10):
    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(
            executor.map(
                lambda site: check(site, username, timeout),
                sites
            )
        )

    return results
