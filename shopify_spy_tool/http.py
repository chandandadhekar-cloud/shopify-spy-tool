"""Tiny HTTP layer on the Python standard library: retries, polite delays, JSON helpers."""

from __future__ import annotations

import gzip
import json
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0 Safari/537.36 shopify-spy-tool"
)


class FetchError(RuntimeError):
    def __init__(self, url: str, status: int | None, message: str):
        super().__init__(f"{message} ({status or 'no status'}) for {url}")
        self.url = url
        self.status = status


class Client:
    """Small HTTP client with retries and a minimum delay between requests."""

    def __init__(self, delay: float = 0.5, retries: int = 3, timeout: float = 30.0):
        self.delay = delay
        self.retries = retries
        self.timeout = timeout
        self._last = 0.0

    def _wait(self) -> None:
        gap = time.monotonic() - self._last
        if gap < self.delay:
            time.sleep(self.delay - gap)
        self._last = time.monotonic()

    def get(self, url: str, accept: str = "*/*") -> bytes:
        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            self._wait()
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": accept,
                    "Accept-Encoding": "gzip",
                    "Accept-Language": "en-US,en;q=0.9",
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = resp.read()
                    if resp.headers.get("Content-Encoding") == "gzip":
                        body = gzip.decompress(body)
                    return body
            except urllib.error.HTTPError as exc:
                last_error = FetchError(url, exc.code, "HTTP error")
                # 429 (rate limited) and 5xx are worth retrying; 4xx are not.
                if exc.code == 429 or exc.code >= 500:
                    retry_after = exc.headers.get("Retry-After") if exc.headers else None
                    pause = float(retry_after) if retry_after and retry_after.isdigit() else 2 ** attempt * 2
                    time.sleep(min(pause, 60))
                    continue
                raise last_error from exc
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                last_error = FetchError(url, None, f"Network error: {exc}")
                time.sleep(2 ** attempt)
        assert last_error is not None
        raise last_error

    def get_text(self, url: str) -> str:
        return self.get(url, accept="text/html,*/*").decode("utf-8", errors="replace")

    def get_json(self, url: str):
        raw = self.get(url, accept="application/json")
        try:
            return json.loads(raw.decode("utf-8", errors="replace"))
        except json.JSONDecodeError as exc:
            raise FetchError(url, 200, "Response was not JSON (the store may block this endpoint)") from exc


def normalize_store_url(value: str) -> str:
    """Turn 'allbirds.com', 'https://allbirds.com/products/x' etc. into 'https://allbirds.com'."""
    value = value.strip()
    if not value:
        raise ValueError("Empty store URL")
    if "://" not in value:
        value = "https://" + value
    parsed = urlparse(value)
    if not parsed.netloc:
        raise ValueError(f"Not a valid URL: {value}")
    return f"https://{parsed.netloc.lower()}"


def product_handle_from_url(value: str) -> str | None:
    """Return the product handle if the URL points at /products/<handle>."""
    if "://" not in value:
        value = "https://" + value
    parts = [p for p in urlparse(value).path.split("/") if p]
    if "products" in parts:
        idx = parts.index("products")
        if idx + 1 < len(parts):
            return parts[idx + 1]
    return None
