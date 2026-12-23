
from concurrent.futures import ThreadPoolExecutor
from threading import local
from typing import Iterable, Mapping

import requests


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

_thread_session = local()


def _session() -> requests.Session:
    session = getattr(_thread_session, "session", None)
    if session is None:
        session = requests.Session()
        session.headers.update(HEADERS)
        _thread_session.session = session
    return session


def check(site: Mapping[str, str], username: str, timeout: float = 8) -> dict[str, str]:
    name = site.get("name", "Unknown").strip() or "Unknown"
    url_template = site.get("url", "")
    url = url_template.replace("{username}", username)

    if not url.startswith(("https://", "http://")):
        return {"site": name, "url": url, "status": "UNKNOWN"}

    try:
        response = _session().get(
            url,
            timeout=timeout,
            allow_redirects=True,
            stream=True,
        )
        status_code = response.status_code
        response.close()

        if status_code in (404, 410):
            status = "NOT_FOUND"
        elif 200 <= status_code < 400:
            status = "POSSIBLE"
        else:
            status = "UNKNOWN"
    except requests.RequestException:
        status = "UNKNOWN"

    return {"site": name, "url": url, "status": status}


def check_all(
    sites: Iterable[Mapping[str, str]],
    username: str,
    timeout: float = 8,
    workers: int = 10,
) -> list[dict[str, str]]:
    if workers <= 0:
        raise ValueError("workers must be greater than zero")

    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="dragonseek") as executor:
        return list(
            executor.map(
                lambda site: check(site, username, timeout),
                sites,
            )
        )
