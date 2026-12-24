import requests

from concurrent.futures import ThreadPoolExecutor, as_completed
from math import isfinite
from threading import Lock, local
from time import monotonic, sleep
from typing import Callable, Iterable, Mapping
from urllib.parse import urlsplit

MAX_WORKERS = 5
MIN_HOST_DELAY = 1.0

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

_thread_session = local()
_host_locks: dict[str, Lock] = {}
_host_last_request: dict[str, float] = {}
_host_lock_guard = Lock()


def _session() -> requests.Session:
    session = getattr(_thread_session, "session", None)
    if session is None:
        session = requests.Session()
        session.headers.update(HEADERS)
        _thread_session.session = session
    return session


def _get_host_lock(host: str) -> Lock:
    with _host_lock_guard:
        return _host_locks.setdefault(host, Lock())


def check(
    site: Mapping[str, str],
    username: str,
    timeout: float = 8,
    host_delay: float = MIN_HOST_DELAY,
) -> dict[str, str]:
    name = site.get("name", "Unknown").strip() or "Unknown"
    url_template = site.get("url", "")
    url = url_template.replace("{username}", username)

    if not url.startswith(("https://", "http://")):
        return {"site": name, "url": url, "status": "UNKNOWN"}

    host = urlsplit(url).netloc.lower()
    host_lock = _get_host_lock(host)
    try:
        with host_lock:
            elapsed = monotonic() - _host_last_request.get(host, 0)
            if elapsed < host_delay:
                sleep(host_delay - elapsed)
            _host_last_request[host] = monotonic()

            with _session().get(
                url,
                timeout=timeout,
                allow_redirects=True,
                stream=True,
            ) as response:
                status_code = response.status_code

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
    workers: int = MAX_WORKERS,
    host_delay: float = MIN_HOST_DELAY,
    on_result: Callable[[dict[str, str]], None] | None = None,
) -> list[dict[str, str]]:
    if workers <= 0:
        raise ValueError("workers must be greater than zero")
    if workers > MAX_WORKERS:
        raise ValueError(f"workers cannot exceed {MAX_WORKERS}")
    if not isfinite(timeout) or timeout <= 0:
        raise ValueError("timeout must be a finite number greater than zero")
    if not isfinite(host_delay) or host_delay < MIN_HOST_DELAY:
        raise ValueError(f"host delay cannot be less than {MIN_HOST_DELAY} second")

    site_list = list(sites)
    results: dict[int, dict[str, str]] = {}
    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="dragonseek") as executor:
        futures = {
            executor.submit(check, site, username, timeout, host_delay): index
            for index, site in enumerate(site_list)
        }
        for future in as_completed(futures):
            result = future.result()
            results[futures[future]] = result
            if on_result is not None:
                on_result(result)

    return [results[index] for index in range(len(site_list))]
