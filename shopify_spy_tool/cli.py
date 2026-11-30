"""Command line: `shopify-spy <command> <store>`."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse

from . import __version__
from .detect import detect_apps, detect_pixels, detect_theme, group_by_category
from .export import SHOPIFY_COLUMNS, SPREADSHEET_COLUMNS, shopify_rows, spreadsheet_rows, write_csv, write_json
from .http import Client, FetchError, product_handle_from_url
from .images import download_images
from .store import Store

NO_CODE_TIP = (
    "Tip: prefer clicks to commands? OrbiTags does all of this in Chrome: "
    "https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb"
    "?utm_source=github&utm_medium=cli&utm_campaign=shopify-spy-tool"
)


def _eprint(*args) -> None:
    print(*args, file=sys.stderr)


def _progress(label: str):
    def show(done: int, total: int) -> None:
        if sys.stderr.isatty():
            sys.stderr.write(f"\r{label}: {done}/{total}")
            if done == total:
                sys.stderr.write("\n")
            sys.stderr.flush()
    return show


def _host(store: Store) -> str:
    return urlparse(store.base).netloc.replace("www.", "")


def _require_shopify(store: Store) -> None:
    if not store.is_shopify():
        raise SystemExit(f"{store.base} does not look like a Shopify store (or it blocks public endpoints).")


def _load_products(store: Store, args) -> list[dict]:
    handle = product_handle_from_url(args.store)
    if handle:
        product = store.product(handle)
        return [product] if product else []
    products = []
    for product in store.iter_products(collection=args.collection, limit=args.limit):
        products.append(product)
        if sys.stderr.isatty() and len(products) % 250 == 0:
            sys.stderr.write(f"\rProducts: {len(products)}")
            sys.stderr.flush()
    if sys.stderr.isatty() and len(products) >= 250:
        sys.stderr.write("\n")
    return products


# ---------------- commands ----------------

def cmd_info(args, client: Client) -> int:
    store = Store(args.store, client)
    meta = store.meta()
    info = {
        "url": store.base,
        "is_shopify": store.is_shopify(),
        "name": meta.get("name"),
        "myshopify_domain": meta.get("myshopify_domain"),
        "currency": meta.get("currency"),
        "country": meta.get("country"),
        "published_products": meta.get("published_products_count"),
        "published_collections": meta.get("published_collections_count"),
        "ships_to": meta.get("ships_to_countries"),
    }
    _print(info, args.json)
    return 0 if info["is_shopify"] else 1


def cmd_export(args, client: Client) -> int:
    store = Store(args.store, client)
    _require_shopify(store)
    products = _load_products(store, args)
    if not products:
        _eprint("No public products found.")
        return 1
    os.makedirs(args.output, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    base = os.path.join(args.output, f"{_host(store)}-{stamp}")
    written: list[str] = []
    if args.format in ("shopify", "all"):
        rows = (row for p in products for row in shopify_rows(p, status=args.status))
        written += write_csv(base + "-shopify-import.csv", SHOPIFY_COLUMNS, rows, split_mb=args.split_mb)
    if args.format in ("spreadsheet", "all"):
        rows = (row for p in products for row in spreadsheet_rows(p, store.base))
        written += write_csv(base + "-products.csv", SPREADSHEET_COLUMNS, rows)
    if args.format in ("json", "all"):
        written.append(write_json(base + "-products.json", products))
    variants = sum(len(p.get("variants") or []) for p in products)
    _eprint(f"Exported {len(products)} products and {variants} variants from {store.base}")
    for path in written:
        print(path)
    return 0


def cmd_images(args, client: Client) -> int:
    store = Store(args.store, client)
    _require_shopify(store)
    products = _load_products(store, args)
    target = os.path.join(args.output, f"{_host(store)}-images")
    path, ok, failed = download_images(products, target, Client(delay=args.image_delay), as_zip=args.zip,
                                       progress=_progress("Images"))
    _eprint(f"Downloaded {ok} images ({failed} failed) from {len(products)} products")
    print(path)
    return 0 if ok else 1


def cmd_theme(args, client: Client) -> int:
    store = Store(args.store, client)
    theme = detect_theme(store.homepage_html())
    if not theme:
        _eprint("No Shopify theme object found. The site may not be on Shopify, or it is headless.")
        return 1
    _print(theme, args.json)
    return 0


def cmd_apps(args, client: Client) -> int:
    store = Store(args.store, client)
    html = store.homepage_html()
    apps = detect_apps(html)
    result = {"apps": group_by_category(apps), "pixels": detect_pixels(html)}
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if not apps:
            print("No known apps found on the homepage (apps on product or cart pages may not show here).")
        for category, names in result["apps"].items():
            print(f"{category}: {', '.join(names)}")
        if result["pixels"]:
            print(f"Tracking pixels: {', '.join(result['pixels'])}")
    return 0


def cmd_spy(args, client: Client) -> int:
    """One report: store info, theme, apps, pixels, catalog stats and best sellers."""
    store = Store(args.store, client)
    _require_shopify(store)
    meta = store.meta()
    html = store.homepage_html()
    products = list(store.iter_products(limit=args.limit))
    prices = [float(v["price"]) for p in products for v in (p.get("variants") or []) if _is_number(v.get("price"))]
    on_sale = sum(
        1 for p in products
        if any(_is_number(v.get("compare_at_price")) and float(v["compare_at_price"]) > float(v.get("price") or 0)
               for v in (p.get("variants") or []))
    )
    in_stock = sum(1 for p in products if any(v.get("available") for v in (p.get("variants") or [])))
    created = sorted(p.get("created_at") for p in products if p.get("created_at"))
    newest = sorted(products, key=lambda p: p.get("published_at") or "", reverse=True)[:5]
    vendors: dict[str, int] = {}
    for p in products:
        vendors[p.get("vendor") or "?"] = vendors.get(p.get("vendor") or "?", 0) + 1
    report = {
        "store": {
            "url": store.base,
            "name": meta.get("name"),
            "myshopify_domain": meta.get("myshopify_domain"),
            "currency": meta.get("currency"),
            "country": meta.get("country"),
        },
        "theme": detect_theme(html),
        "apps": group_by_category(detect_apps(html)),
        "pixels": detect_pixels(html),
        "catalog": {
            "products_read": len(products),
            "published_products": meta.get("published_products_count"),
            "variants": sum(len(p.get("variants") or []) for p in products),
            "in_stock_products": in_stock,
            "products_on_sale": on_sale,
            "price_min": min(prices) if prices else None,
            "price_max": max(prices) if prices else None,
            "price_avg": round(sum(prices) / len(prices), 2) if prices else None,
            "oldest_product_created": created[0] if created else None,
            "top_vendors": sorted(vendors.items(), key=lambda kv: -kv[1])[:5],
        },
        "newest_products": [{"title": p.get("title"), "published_at": p.get("published_at")} for p in newest],
        "best_sellers": [
            {"title": p.get("title"), "price": (p.get("variants") or [{}])[0].get("price"),
             "url": f"{store.base}/products/{p.get('handle')}"}
            for p in store.best_sellers(limit=args.best_sellers)
        ],
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        _print_report(report)
    return 0


# ---------------- output helpers ----------------

def _is_number(value) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def _print(data: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    width = max(len(k) for k in data) if data else 0
    for key, value in data.items():
        if isinstance(value, list):
            value = ", ".join(map(str, value))
        print(f"{key.replace('_', ' ').ljust(width)}  {value}")


def _print_report(r: dict) -> None:
    s, t, c = r["store"], r["theme"], r["catalog"]
    print(f"\n== {s['name'] or s['url']} ==")
    print(f"URL: {s['url']}   myshopify: {s['myshopify_domain']}   currency: {s['currency']}   country: {s['country']}")
    if t:
        flag = " (renamed/custom copy)" if t.get("custom_or_renamed") else ""
        print(f"\nTheme: {t.get('name')}  based on {t.get('base_theme')} v{t.get('version')}{flag}")
    print("\nApps:")
    for category, names in r["apps"].items() or [("-", ["none detected"])]:
        print(f"  {category}: {', '.join(names)}")
    if not r["apps"]:
        print("  none detected on the homepage")
    print(f"Pixels: {', '.join(r['pixels']) or 'none detected'}")
    print("\nCatalog:")
    print(f"  products read: {c['products_read']} (store says {c['published_products']} published), "
          f"variants: {c['variants']}")
    print(f"  in stock: {c['in_stock_products']}   on sale: {c['products_on_sale']}")
    if c["price_avg"] is not None:
        print(f"  price: {c['price_min']} to {c['price_max']}, average {c['price_avg']} {s['currency'] or ''}")
    print(f"  oldest product created: {c['oldest_product_created']}")
    print(f"  top vendors: {', '.join(f'{v} ({n})' for v, n in c['top_vendors'])}")
    print("\nNewest products:")
    for p in r["newest_products"]:
        print(f"  {p['published_at'][:10] if p['published_at'] else '?'}  {p['title']}")
    print("\nBest sellers (the store's own 'Best selling' sort, not sales numbers):")
    for n, p in enumerate(r["best_sellers"], start=1):
        print(f"  {n:>2}. {p['title']}  {p['price']}")
    print()


# ---------------- argument parsing ----------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shopify-spy",
        description="Research any public Shopify store: export products to CSV, download images, "
                    "detect the theme, apps and pixels.",
        epilog=NO_CODE_TIP,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--delay", type=float, default=0.5, help="seconds between requests (default 0.5)")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name: str, help_text: str):
        p = sub.add_parser(name, help=help_text, description=help_text, epilog=NO_CODE_TIP)
        p.add_argument("store", help="store URL, e.g. allbirds.com or a /products/<handle> URL")
        return p

    p = add("spy", "Full report: theme, apps, pixels, catalog stats, newest products and best sellers")
    p.add_argument("--limit", type=int, default=None, help="read at most N products")
    p.add_argument("--best-sellers", type=int, default=10, help="how many best sellers to list (default 10)")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.set_defaults(func=cmd_spy)

    p = add("export", "Export products to a Shopify import CSV, a spreadsheet CSV and/or JSON")
    p.add_argument("-f", "--format", choices=["shopify", "spreadsheet", "json", "all"], default="all")
    p.add_argument("-o", "--output", default="output", help="output folder (default ./output)")
    p.add_argument("-c", "--collection", help="only this collection handle, e.g. 'mens-shoes'")
    p.add_argument("--limit", type=int, help="stop after N products")
    p.add_argument("--status", choices=["draft", "active"], default="draft",
                   help="Status column in the Shopify CSV (default draft, so nothing goes live by accident)")
    p.add_argument("--split-mb", type=float, default=15,
                   help="split the Shopify CSV into parts under this size (Shopify's import limit is 15 MB)")
    p.set_defaults(func=cmd_export)

    p = add("images", "Download every product image (one folder per product, or one ZIP)")
    p.add_argument("-o", "--output", default="output")
    p.add_argument("-c", "--collection", help="only this collection handle")
    p.add_argument("--limit", type=int, help="only the first N products")
    p.add_argument("--zip", action="store_true", help="write a single ZIP file")
    p.add_argument("--image-delay", type=float, default=0.1, help="seconds between image downloads")
    p.set_defaults(func=cmd_images)

    p = add("theme", "Detect the Shopify theme, its base theme and version")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_theme)

    p = add("apps", "Detect Shopify apps and tracking pixels on the storefront")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_apps)

    p = add("info", "Check a URL is a Shopify store and show its myshopify domain, currency and counts")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_info)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    client = Client(delay=args.delay)
    try:
        return args.func(args, client)
    except FetchError as exc:
        _eprint(f"Error: {exc}")
        return 2
    except KeyboardInterrupt:
        return 130
