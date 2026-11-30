"""Read a public Shopify storefront: store info, products, collections."""

from __future__ import annotations

import re
from typing import Iterator

from .http import Client, FetchError, normalize_store_url

PAGE_SIZE = 250  # the maximum Shopify's public products.json returns per page


class Store:
    def __init__(self, url: str, client: Client | None = None):
        self.base = normalize_store_url(url)
        self.client = client or Client()
        self._meta: dict | None = None

    # ---------- store-level info ----------

    def meta(self) -> dict:
        """Public /meta.json: name, currency, myshopify domain, product counts."""
        if self._meta is None:
            try:
                data = self.client.get_json(f"{self.base}/meta.json")
                self._meta = data if isinstance(data, dict) else {}
            except FetchError:
                self._meta = {}
        return self._meta

    def is_shopify(self) -> bool:
        if self.meta().get("myshopify_domain"):
            return True
        try:
            data = self.client.get_json(f"{self.base}/products.json?limit=1")
            return isinstance(data, dict) and "products" in data
        except FetchError:
            return False

    def homepage_html(self) -> str:
        return self.client.get_text(self.base + "/")

    # ---------- products ----------

    def iter_products(self, collection: str | None = None, limit: int | None = None) -> Iterator[dict]:
        """Yield every public product, paginating products.json 250 at a time."""
        path = f"/collections/{collection}/products.json" if collection else "/products.json"
        seen: set[int] = set()
        page = 1
        count = 0
        while True:
            data = self.client.get_json(f"{self.base}{path}?limit={PAGE_SIZE}&page={page}")
            products = data.get("products", []) if isinstance(data, dict) else []
            if not products:
                return
            new = 0
            for product in products:
                pid = product.get("id")
                if pid in seen:
                    continue
                seen.add(pid)
                new += 1
                yield product
                count += 1
                if limit and count >= limit:
                    return
            if new == 0:  # the store keeps returning the same page: stop
                return
            page += 1

    def product(self, handle: str) -> dict:
        data = self.client.get_json(f"{self.base}/products/{handle}.json")
        return data.get("product", {}) if isinstance(data, dict) else {}

    def collections(self) -> list[dict]:
        out: list[dict] = []
        page = 1
        while True:
            data = self.client.get_json(f"{self.base}/collections.json?limit={PAGE_SIZE}&page={page}")
            batch = data.get("collections", []) if isinstance(data, dict) else []
            if not batch:
                return out
            out.extend(batch)
            page += 1

    def best_sellers(self, limit: int = 10) -> list[dict]:
        """Products in the store's own 'Best selling' order of /collections/all.

        Shopify ranks this sort by the store's recent sales, so it is the closest public
        signal of what sells. It is an order, not a sales number. The JSON feed ignores
        sort_by, so the order is read from the collection page HTML.
        """
        try:
            html = self.client.get_text(f"{self.base}/collections/all?sort_by=best-selling")
        except FetchError:
            return []
        handles: list[str] = []
        for handle in re.findall(r'/products/([A-Za-z0-9%_.-]+)', html):
            handle = handle.split(".")[0]
            if handle not in handles:
                handles.append(handle)
            if len(handles) >= limit:
                break
        out = []
        for handle in handles:
            try:
                product = self.product(handle)
            except FetchError:
                continue
            if product:
                out.append(product)
        return out
