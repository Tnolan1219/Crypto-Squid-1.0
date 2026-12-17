from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

UA = "viral-scout/0.1 (content research; public metrics only)"


class HttpError(RuntimeError):
    pass


def get_json(url: str, params: dict[str, Any] | None = None, headers: dict[str, str] | None = None,
             method: str = "GET", body: dict | None = None, retries: int = 2, timeout: int = 30) -> Any:
    if params:
        url = f"{url}{'&' if '?' in url else '?'}{urllib.parse.urlencode(params)}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": UA, "Accept": "application/json",
                                          **({"Content-Type": "application/json"} if data else {}), **(headers or {})})
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:  # 4xx are not worth retrying except 429
            detail = e.read().decode("utf-8", "replace")[:300]
            if e.code != 429 and e.code < 500:
                raise HttpError(f"HTTP {e.code} from {url.split('?')[0]}: {detail}") from e
            last = HttpError(f"HTTP {e.code}: {detail}")
        except (urllib.error.URLError, TimeoutError) as e:
            last = e
        time.sleep(1.5 * (attempt + 1))
    raise HttpError(f"gave up on {url.split('?')[0]}: {last}")
