# Shopify Spy Tool: Shopify Scraper, Theme Detector and App Detector

[![tests](https://github.com/chandandadhekar-cloud/shopify-spy-tool/actions/workflows/tests.yml/badge.svg)](https://github.com/chandandadhekar-cloud/shopify-spy-tool/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

**shopify-spy-tool** is a free, open source **Shopify spy tool** for the command line. Give it any public Shopify store and it will:

- **Scrape every product** and export it to a **Shopify import CSV** (ready for Products → Import), a spreadsheet CSV for Excel or Google Sheets, or JSON
- **Download all product images**, one folder per product or a single ZIP
- **Detect the Shopify theme** the store runs, the theme it was built from, and its version
- **Detect the Shopify apps** and tracking pixels (Meta, TikTok, GA4, GTM and more) on the storefront
- Show a **one-page store report**: catalog size, price range, discounts, stock, newest products and best sellers

It uses only the Python standard library. No API key, no login, no browser.

```bash
pip install git+https://github.com/chandandadhekar-cloud/shopify-spy-tool
shopify-spy spy allbirds.com
```

> **Prefer clicks to commands?** [**OrbiTags for Chrome**](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=readme&utm_campaign=shopify-spy-tool) does all of this in your browser, with no code: export any store's products to a Shopify, WooCommerce or JSON file, download all images as a ZIP, see a store's theme, apps, estimated traffic and best sellers, track competitors for new products and price drops, and import products from other Shopify stores, Amazon or AliExpress into your own store in one click.

---

## Contents

- [Install](#install)
- [Shopify store report (the "spy" command)](#shopify-store-report)
- [Shopify scraper: export products to CSV](#shopify-scraper-export-products-to-csv)
- [Shopify image downloader](#shopify-image-downloader)
- [Shopify theme detector](#shopify-theme-detector)
- [Shopify app detector](#shopify-app-detector)
- [Use it as a Python library](#use-it-as-a-python-library)
- [How it works](#how-it-works)
- [Limits](#limits)
- [Guides](#guides)
- [FAQ](#faq)

## Install

Python 3.10 or newer.

```bash
pip install git+https://github.com/chandandadhekar-cloud/shopify-spy-tool
```

Or run it without installing:

```bash
git clone https://github.com/chandandadhekar-cloud/shopify-spy-tool
cd shopify-spy-tool
python -m shopify_spy_tool spy gymshark.com
```

## Shopify store report

`spy` puts everything on one screen: the theme, the apps, the pixels, catalog stats and the store's own best-selling order. Real output, captured on 30 November 2026:

```text
$ shopify-spy spy allbirds.com

== Allbirds ==
URL: https://allbirds.com   myshopify: weareallbirds.myshopify.com   currency: USD   country: US

Theme: [DNAM Theme July 2026]  based on allbirds-theme v1.231.12 (renamed/custom copy)

Apps:
  Email & SMS: Attentive
  Privacy & cookies: Consentmo GDPR, OneTrust
  Product page: Back in Stock (Klaviyo/Notify)
  Returns: Loop Returns
Pixels: Google Tag Manager, Microsoft Clarity, Triple Whale, Elevar

Catalog:
  products read: 329 (store says 329 published), variants: 3686
  in stock: 324   on sale: 200
  price: 0.8 to 500.0, average 83.7 USD
  oldest product created: 2020-01-20T12:03:54-08:00
  top vendors: Allbirds (328), re:do (1)

Newest products:
  2026-11-27  Women's SuperLight Tree Runner - Natural Black (Blizzard Sole)
  2026-11-27  Women's Recycled Tee - Logo - Heathered Grey
  ...

Best sellers (the store's own 'Best selling' sort, not sales numbers):
   1. Digital Gift Card  15.00
   2. Men's Tree Runner NZ - Medium Grey (Blizzard Sole)  60.00
   3. Men's Runner NZ Slip On - Mushroom (Mushroom Sole)  105.00
```

Add `--json` for machine-readable output, `--limit 500` to read only part of a big catalog.

## Shopify scraper: export products to CSV

```bash
# Everything: Shopify import CSV + spreadsheet CSV + JSON
shopify-spy export allbirds.com

# Only a Shopify-ready CSV, only one collection
shopify-spy export allbirds.com -f shopify -c mens

# A single product
shopify-spy export https://allbirds.com/products/mens-tree-runners

# First 100 products, as JSON
shopify-spy export gymshark.com -f json --limit 100
```

What you get in `./output/`:

| File | What it is |
| --- | --- |
| `<store>-<date>-shopify-import.csv` | Shopify's product CSV layout: handle, title, description, vendor, type, tags, up to 3 options, every variant with SKU, price, compare-at price and weight, every image with position and alt text. Imports as **draft** by default (`--status active` to change). |
| `<store>-<date>-products.csv` | One row per variant for analysis: price, compare-at price, **discount %**, in stock, image, product URL, created and published dates. Opens in Excel and Google Sheets. |
| `<store>-<date>-products.json` | The raw public product data. |

Big catalogs: Shopify's importer rejects CSV files over 15 MB, so the Shopify CSV is split into `-part1`, `-part2`... files under 15 MB, never cutting a product in half. Change the size with `--split-mb`.

Full column list: [Shopify product CSV fields](docs/shopify-product-csv-fields.md).

## Shopify image downloader

```bash
# One folder per product
shopify-spy images allbirds.com

# One ZIP file, only the 'womens' collection
shopify-spy images allbirds.com -c womens --zip
```

Images come from Shopify's CDN at their original size. More: [download all images from a Shopify store](docs/shopify-image-downloader.md).

## Shopify theme detector

```text
$ shopify-spy theme allbirds.com
name               [DNAM Theme July 2026]
base theme         allbirds-theme
version            1.231.12
theme store id     None
custom or renamed  True
```

`base theme` is the theme the store started from, even when the merchant renamed their copy (for example a theme called "Main Theme - Copy" that is really Dawn 15). If it is a Theme Store theme you also get its Theme Store link. More: [what Shopify theme is this store using](docs/shopify-theme-detector.md).

## Shopify app detector

```text
$ shopify-spy apps allbirds.com
Email & SMS: Attentive
Privacy & cookies: Consentmo GDPR, OneTrust
Product page: Back in Stock (Klaviyo/Notify)
Returns: Loop Returns
Tracking pixels: Google Tag Manager, Microsoft Clarity, Triple Whale, Elevar
```

The detector knows 75+ popular apps across reviews, email and SMS, upsell, search, loyalty, subscriptions, buy now pay later, support, page builders, shipping and privacy, plus any app embed served from Shopify's extension CDN. More: [find what apps a Shopify store uses](docs/shopify-app-detector.md).

## Use it as a Python library

```python
from shopify_spy_tool import Store, detect_theme, detect_apps

store = Store("allbirds.com")
print(store.meta()["myshopify_domain"])          # weareallbirds.myshopify.com

for product in store.iter_products(limit=50):     # paginates 250 at a time
    print(product["title"], product["variants"][0]["price"])

html = store.homepage_html()
print(detect_theme(html)["base_theme"])
print([a["name"] for a in detect_apps(html)])
```

## How it works

Every Shopify storefront publishes the same public files that any visitor's browser can read:

| Endpoint | Used for |
| --- | --- |
| `/meta.json` | Store name, myshopify domain, currency, product and collection counts |
| `/products.json?limit=250&page=N` | The full product catalog, 250 products per page |
| `/collections/<handle>/products.json` | One collection's products |
| `/products/<handle>.json` | A single product |
| `/collections/all?sort_by=best-selling` | The store's own best-selling order |
| Homepage HTML (`Shopify.theme`, script tags) | Theme, apps and pixels |

The tool waits 0.5 s between requests by default (`--delay`) and backs off when a store rate-limits.

## Limits

- Only **public** data. Inventory counts, costs, orders and real sales numbers are not public, so no tool can read them from the storefront. "Best sellers" is the store's own sort order, not a sales figure.
- Some stores turn off `products.json`, run a headless storefront, or block automated requests. Then the export fails with a clear error.
- App detection reads the homepage. Apps that only load on product, cart or checkout pages may not show.

If you need sales and traffic **estimates**, competitor tracking or one-click import into your own store, that is what the [OrbiTags extension](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=readme&utm_campaign=shopify-spy-tool) adds on top of this public data.

## Guides

- [Shopify scraper: export products from any Shopify store](docs/shopify-scraper.md)
- [Export Shopify products to Excel or Google Sheets](docs/export-shopify-products-to-excel.md)
- [Shopify theme detector: what theme is this store using?](docs/shopify-theme-detector.md)
- [Shopify app detector: what apps is this store using?](docs/shopify-app-detector.md)
- [Shopify image downloader: download all product images](docs/shopify-image-downloader.md)
- [Shopify product CSV fields reference](docs/shopify-product-csv-fields.md)
- [Shopify spy Chrome extensions compared](docs/shopify-spy-chrome-extensions.md)

## FAQ

**Is it legal to scrape a Shopify store?**
This tool only reads data the store publishes to every visitor. That does not make every use fine: product photos and descriptions are usually copyrighted, so research and price comparison are one thing, copying someone's catalog into your own store is another. Check the store's terms and your local law, and only republish content you have rights to.

**Does it work on any Shopify store?**
On most of them. It needs the public `products.json` feed, which almost every Shopify store leaves on. Headless stores and stores that block bots will fail.

**Can I import the CSV into my own Shopify store?**
Yes. In your Shopify admin go to Products → Import and upload the `-shopify-import.csv` file. Products arrive as drafts so you can review prices, titles and photos first.

**Does it show a store's sales or revenue?**
No. Sales numbers are private to the store owner. Any tool that shows them is estimating.

**Is there a version without the command line?**
Yes, [OrbiTags for Chrome](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=readme&utm_campaign=shopify-spy-tool) does the export, image ZIP, theme and app detection and store analysis from a toolbar button.

## Contributing

App signatures live in [`shopify_spy_tool/detect.py`](shopify_spy_tool/detect.py). Missing an app? Open a pull request with its name, category and a script host or global it injects. Run the tests with `python -m unittest discover -s tests`.

## License

MIT. Not affiliated with, endorsed by or sponsored by Shopify Inc. Shopify is a trademark of Shopify Inc.
