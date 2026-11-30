"""Download every product image of a Shopify store, optionally into one ZIP."""

from __future__ import annotations

import os
import re
import zipfile
from urllib.parse import urlparse

from .http import Client, FetchError


def _clean(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")[:120] or "image"


def image_jobs(products: list[dict]) -> list[tuple[str, str]]:
    """(url, relative file path) for every image, grouped in one folder per product handle."""
    jobs = []
    for product in products:
        handle = _clean(product.get("handle") or str(product.get("id")))
        images = sorted(product.get("images") or [], key=lambda i: i.get("position") or 0)
        for n, image in enumerate(images, start=1):
            src = image.get("src")
            if not src:
                continue
            if src.startswith("//"):
                src = "https:" + src
            ext = os.path.splitext(urlparse(src).path)[1] or ".jpg"
            jobs.append((src, f"{handle}/{n:02d}{ext}"))
    return jobs


def download_images(products: list[dict], out_dir: str, client: Client | None = None,
                    as_zip: bool = False, progress=None) -> tuple[str, int, int]:
    """Returns (output path, downloaded count, failed count)."""
    client = client or Client(delay=0.1)
    jobs = image_jobs(products)
    ok = failed = 0
    if as_zip:
        os.makedirs(os.path.dirname(out_dir) or ".", exist_ok=True)
        target = out_dir if out_dir.endswith(".zip") else out_dir.rstrip("/") + ".zip"
        with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_STORED) as zf:
            for i, (url, rel) in enumerate(jobs, start=1):
                try:
                    zf.writestr(rel, client.get(url))
                    ok += 1
                except FetchError:
                    failed += 1
                if progress:
                    progress(i, len(jobs))
        return target, ok, failed
    for i, (url, rel) in enumerate(jobs, start=1):
        path = os.path.join(out_dir, rel)
        if os.path.exists(path):
            ok += 1
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            data = client.get(url)
            with open(path, "wb") as fh:
                fh.write(data)
            ok += 1
        except FetchError:
            failed += 1
        if progress:
            progress(i, len(jobs))
    return out_dir, ok, failed
