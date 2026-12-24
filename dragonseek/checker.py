from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from math import isfinite
from threading import Lock, local
from time import monotonic, sleep
from typing import Callable, Iterable, Iterator, Mapping
from urllib.parse import urlsplit

import requests

MAX_WORKERS = 10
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
    def report_result(_: str, result: dict[str, str]) -> None:
        if on_result is not None:
            on_result(result)

    for _, results in check_many(
        sites,
        [username],
        timeout=timeout,
        workers=workers,
        host_delay=host_delay,
        on_result=report_result,
    ):
        return results
    return []


def check_many(
    sites: Iterable[Mapping[str, str]],
    usernames: Iterable[str],
    timeout: float = 8,
    workers: int = MAX_WORKERS,
    host_delay: float = MIN_HOST_DELAY,
    on_result: Callable[[str, dict[str, str]], None] | None = None,
) -> Iterator[tuple[str, list[dict[str, str]]]]:
    """Check usernames across sites with a shared, bounded worker pool."""
    if workers <= 0:
        raise ValueError("workers must be greater than zero")
    if workers > MAX_WORKERS:
        raise ValueError(f"workers cannot exceed {MAX_WORKERS}")
    if not isfinite(timeout) or timeout <= 0:
        raise ValueError("timeout must be a finite number greater than zero")
    if not isfinite(host_delay) or host_delay < MIN_HOST_DELAY:
        raise ValueError(f"host delay cannot be less than {MIN_HOST_DELAY} second")

    site_list = list(sites)
    username_list = list(usernames)
    if not site_list:
        for username in username_list:
            yield username, []
        return

    def generate_tasks() -> Iterator[tuple[int, str, int, Mapping[str, str]]]:
        for chunk_start in range(0, len(username_list), workers):
            user_chunk = list(
                enumerate(
                    username_list[chunk_start : chunk_start + workers],
                    start=chunk_start,
                )
            )
            for site_offset in range(len(site_list)):
                for user_index, username in user_chunk:
                    site_index = (site_offset + user_index - chunk_start) % len(site_list)
                    yield user_index, username, site_index, site_list[site_index]

    tasks = iter(generate_tasks())
    active: dict[Future[dict[str, str]], tuple[int, str, int]] = {}
    results: dict[int, dict[int, dict[str, str]]] = {}
    completed_counts = [0] * len(username_list)
    max_pending = workers * 2

    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="dragonseek") as executor:
        def submit_available() -> None:
            while len(active) < max_pending:
                try:
                    user_index, username, site_index, site = next(tasks)
                except StopIteration:
                    return
                future = executor.submit(check, site, username, timeout, host_delay)
                active[future] = (user_index, username, site_index)

        submit_available()
        while active:
            finished, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in finished:
                user_index, username, site_index = active.pop(future)
                result = future.result()
                results.setdefault(user_index, {})[site_index] = result
                completed_counts[user_index] += 1
                if on_result is not None:
                    on_result(username, result)

                if completed_counts[user_index] == len(site_list):
                    user_results = results.pop(user_index)
                    ordered_results = [
                        user_results[index]
                        for index in range(len(site_list))
                    ]
                    yield username, ordered_results

            submit_available()
