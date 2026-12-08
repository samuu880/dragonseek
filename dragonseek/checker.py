
import requests
from requests.exceptions import RequestException

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Android; DragonSeek/2.0)"
    }


    def check(site, username, timeout=8):
        url = site["url"].format(username=username)

            result = {
                    "site": site["name"],
                            "url": url,
                                    "status": "UNKNOWN",
                                            "http_code": None
                                                }

                                                    try:
                                                            with requests.get(
                                                                        url,
                                                                                    headers=HEADERS,
                                                                                                timeout=timeout,
                                                                                                            allow_redirects=True,
                                                                                                                        stream=True
                                                                                                                                ) as response:

                                                                                                                                            code = response.status_code
                                                                                                                                                        result["http_code"] = code
                                                                                                                                                                    result["url"] = response.url

                                                                                                                                                                                if code in (404, 410):
                                                                                                                                                                                                result["status"] = "NOT_FOUND"

                                                                                                                                                                                                            elif 200 <= code < 300:
                                                                                                                                                                                                                            result["status"] = "POSSIBLE"

                                                                                                                                                                                                                                        elif code in (401, 403, 429):
                                                                                                                                                                                                                                                        result["status"] = "UNKNOWN"

                                                                                                                                                                                                                                                            except RequestException as error:
                                                                                                                                                                                                                                                                    result["error"] = type(error).__name__

                                                                                                                                                                                                                                                                        return result
                                                                                                                                                                                                                                                                        