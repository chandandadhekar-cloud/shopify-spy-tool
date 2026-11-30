"""Turn products.json data into a Shopify import CSV, a spreadsheet CSV or JSON."""

from __future__ import annotations

import csv
import io
import json
import os
from typing import Iterable

# Columns of Shopify's product CSV template (the subset a public storefront can fill).
# Docs: https://help.shopify.com/en/manual/products/import-export/using-csv
SHOPIFY_COLUMNS = [
    "Handle", "Title", "Body (HTML)", "Vendor", "Product Category", "Type", "Tags", "Published",
    "Option1 Name", "Option1 Value", "Option2 Name", "Option2 Value", "Option3 Name", "Option3 Value",
    "Variant SKU", "Variant Grams", "Variant Inventory Tracker", "Variant Inventory Qty",
    "Variant Inventory Policy", "Variant Fulfillment Service", "Variant Price", "Variant Compare At Price",
    "Variant Requires Shipping", "Variant Taxable", "Variant Barcode", "Image Src", "Image Position",
    "Image Alt Text", "Gift Card", "SEO Title", "SEO Description", "Variant Image", "Variant Weight Unit",
    "Cost per item", "Status",
]

SPREADSHEET_COLUMNS = [
    "product_id", "variant_id", "handle", "title", "variant_title", "vendor", "product_type", "tags",
    "option1", "option2", "option3", "sku", "price", "compare_at_price", "discount_pct", "available",
    "grams", "requires_shipping", "taxable", "image", "product_url", "created_at", "published_at",
    "updated_at",
]


def _tags(product: dict) -> str:
    tags = product.get("tags") or []
    return ", ".join(tags) if isinstance(tags, list) else str(tags)


def _bool(value) -> str:
    return "TRUE" if value else "FALSE"


def shopify_rows(product: dict, status: str = "draft") -> list[dict]:
    """Rows for one product in Shopify's import layout.

    Row 1 carries the product fields, the first variant and the first image.
    Further rows carry the other variants, then any images not yet listed.
    """
    handle = product.get("handle", "")
    options = product.get("options") or []
    option_names = [o.get("name", "") for o in options][:3]
    images = sorted(product.get("images") or [], key=lambda i: i.get("position") or 0)
    image_by_id = {img.get("id"): img.get("src", "") for img in images}
    variants = product.get("variants") or [{}]

    rows: list[dict] = []
    for index, variant in enumerate(variants):
        row = dict.fromkeys(SHOPIFY_COLUMNS, "")
        row["Handle"] = handle
        if index == 0:
            row.update({
                "Title": product.get("title", ""),
                "Body (HTML)": product.get("body_html") or "",
                "Vendor": product.get("vendor", ""),
                "Type": product.get("product_type", ""),
                "Tags": _tags(product),
                "Published": _bool(status == "active"),
                "Gift Card": "FALSE",
                "Status": status,
            })
            for n, name in enumerate(option_names, start=1):
                row[f"Option{n} Name"] = name
        for n in range(1, 4):
            value = variant.get(f"option{n}")
            if value is not None and n <= max(len(option_names), 1):
                row[f"Option{n} Value"] = value
        # Shopify needs an option on every product; single-variant products use "Title".
        if not option_names and index == 0:
            row["Option1 Name"] = "Title"
            row["Option1 Value"] = variant.get("option1") or "Default Title"
        compare = variant.get("compare_at_price")
        row.update({
            "Variant SKU": variant.get("sku") or "",
            "Variant Grams": variant.get("grams", 0) or 0,
            "Variant Inventory Policy": "deny",
            "Variant Fulfillment Service": "manual",
            "Variant Price": variant.get("price", ""),
            "Variant Compare At Price": compare if compare not in (None, "") else "",
            "Variant Requires Shipping": _bool(variant.get("requires_shipping", True)),
            "Variant Taxable": _bool(variant.get("taxable", True)),
            "Variant Weight Unit": "g",
        })
        featured = variant.get("featured_image") or {}
        variant_image = featured.get("src") if isinstance(featured, dict) else None
        if not variant_image and variant.get("image_id"):
            variant_image = image_by_id.get(variant.get("image_id"))
        row["Variant Image"] = variant_image or ""
        if index < len(images):
            row["Image Src"] = images[index].get("src", "")
            row["Image Position"] = index + 1
            row["Image Alt Text"] = images[index].get("alt") or ""
        rows.append(row)

    for index in range(len(variants), len(images)):
        row = dict.fromkeys(SHOPIFY_COLUMNS, "")
        row["Handle"] = handle
        row["Image Src"] = images[index].get("src", "")
        row["Image Position"] = index + 1
        row["Image Alt Text"] = images[index].get("alt") or ""
        rows.append(row)
    return rows


def spreadsheet_rows(product: dict, store_base: str) -> list[dict]:
    """One row per variant with analysis-friendly columns (opens cleanly in Excel or Sheets)."""
    images = sorted(product.get("images") or [], key=lambda i: i.get("position") or 0)
    first_image = images[0].get("src", "") if images else ""
    rows = []
    for variant in product.get("variants") or []:
        price = _to_float(variant.get("price"))
        compare = _to_float(variant.get("compare_at_price"))
        discount = round((compare - price) / compare * 100, 1) if compare and price and compare > price else ""
        featured = variant.get("featured_image") or {}
        rows.append({
            "product_id": product.get("id"),
            "variant_id": variant.get("id"),
            "handle": product.get("handle"),
            "title": product.get("title"),
            "variant_title": variant.get("title"),
            "vendor": product.get("vendor"),
            "product_type": product.get("product_type"),
            "tags": _tags(product),
            "option1": variant.get("option1") or "",
            "option2": variant.get("option2") or "",
            "option3": variant.get("option3") or "",
            "sku": variant.get("sku") or "",
            "price": variant.get("price"),
            "compare_at_price": variant.get("compare_at_price") or "",
            "discount_pct": discount,
            "available": variant.get("available"),
            "grams": variant.get("grams"),
            "requires_shipping": variant.get("requires_shipping"),
            "taxable": variant.get("taxable"),
            "image": (featured.get("src") if isinstance(featured, dict) else None) or first_image,
            "product_url": f"{store_base}/products/{product.get('handle')}",
            "created_at": product.get("created_at"),
            "published_at": product.get("published_at"),
            "updated_at": product.get("updated_at"),
        })
    return rows


def _to_float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def write_csv(path: str, columns: list[str], rows: Iterable[dict], split_mb: float | None = None) -> list[str]:
    """Write rows to CSV. With split_mb, start a new numbered file before a part passes that size.

    Shopify's product import rejects files over 15 MB, so `split_mb=15` keeps every part importable.
    Rows of one product (same Handle) are never split across files.
    """
    limit = int(split_mb * 1024 * 1024) if split_mb else None
    written: list[str] = []
    base, ext = os.path.splitext(path)

    def header() -> str:
        buf = io.StringIO()
        csv.writer(buf).writerow(columns)
        return buf.getvalue()

    part = 1
    current_path = path if not limit else f"{base}-part{part}{ext}"
    fh = open(current_path, "w", newline="", encoding="utf-8")
    fh.write(header())
    size = len(header().encode())
    written.append(current_path)

    group: list[str] = []
    group_key = None

    def flush_group() -> None:
        nonlocal fh, size, part, current_path
        if not group:
            return
        chunk = "".join(group)
        chunk_size = len(chunk.encode())
        if limit and size + chunk_size > limit and size > len(header().encode()):
            fh.close()
            part += 1
            current_path = f"{base}-part{part}{ext}"
            fh = open(current_path, "w", newline="", encoding="utf-8")
            fh.write(header())
            size = len(header().encode())
            written.append(current_path)
        fh.write(chunk)
        size += chunk_size

    for row in rows:
        key = row.get("Handle", row.get("handle"))
        if key != group_key:
            flush_group()
            group = []
            group_key = key
        buf = io.StringIO()
        csv.writer(buf).writerow([row.get(c, "") for c in columns])
        group.append(buf.getvalue())
    flush_group()
    fh.close()
    if limit and len(written) == 1:  # everything fit in one file: drop the "-part1" suffix
        os.replace(written[0], path)
        written = [path]
    return written


def write_json(path: str, products: list[dict]) -> str:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"products": products}, fh, ensure_ascii=False, indent=2)
    return path
