---
title: Shopify Scraper - Export Products From Any Shopify Store to CSV
description: Free Shopify scraper. Export every product, variant and image from any Shopify store to a Shopify import CSV, Excel-ready CSV or JSON. Manual method, CLI and Chrome options.
---

# Shopify Scraper: Export Products From Any Shopify Store to CSV

Every Shopify store publishes its catalog at `/products.json`. A **Shopify scraper** reads that feed page by page and writes the products, variants and images to a file. This page shows the manual way, a free open source scraper, and a no-code option.

## Method 1: read products.json in your browser

Open this URL, replacing the domain:

```
https://allbirds.com/products.json?limit=250&page=1
```

You get up to 250 products as JSON. Change `page=1` to `page=2`, `3` and so on until you get `{"products":[]}`. Variations:

| URL | Returns |
| --- | --- |
| `/products.json?limit=250&page=N` | All products, 250 per page |
| `/collections/<handle>/products.json?limit=250` | Products in one collection |
| `/products/<handle>.json` | One product |
| `/collections.json` | The list of collections |
| `/meta.json` | Store name, currency and product count |

Fine for a quick look. For a real export you need to paginate, flatten variants into rows and map fields to Shopify's CSV columns, which is what the tool below does.

## Method 2: the free command-line Shopify scraper

[shopify-spy-tool](https://github.com/chandandadhekar-cloud/shopify-spy-tool) is a Python scraper with no dependencies:

```bash
pip install git+https://github.com/chandandadhekar-cloud/shopify-spy-tool

shopify-spy export allbirds.com                 # Shopify CSV + spreadsheet CSV + JSON
shopify-spy export allbirds.com -c mens         # filter by collection
shopify-spy export allbirds.com/products/mens-tree-runners   # one product
shopify-spy export gymshark.com --limit 200     # first 200 products
```

```text
Exported 329 products and 3686 variants from https://allbirds.com
output/allbirds.com-2026-11-30-shopify-import.csv
output/allbirds.com-2026-11-30-products.csv
output/allbirds.com-2026-11-30-products.json
```

What it handles for you:

- **Pagination** through the whole catalog, with duplicate protection
- **Variants and options**: up to three options per product, one CSV row per variant
- **Images**: every image with its position and alt text, plus each variant's image
- **Shopify's 15 MB import limit**: big exports are split into parts, never splitting a product
- **Draft status** by default, so imported products do not go live by accident
- **Rate limits**: a polite delay between requests and automatic back-off on HTTP 429

Then in your Shopify admin go to **Products → Import** and upload the `-shopify-import.csv` file.

## Method 3: no code, in Chrome

[OrbiTags for Chrome](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=docs&utm_campaign=shopify-scraper) exports any public Shopify store to a Shopify CSV, WooCommerce CSV or JSON from the toolbar. You can filter by collection, vendor, type, best selling, new, on sale or out of stock before exporting, download all images as a ZIP, and import single products straight into your own store as drafts with your markup.

## What a Shopify scraper can and cannot get

| Available (public) | Not available (private to the owner) |
| --- | --- |
| Title, description, vendor, type, tags | Inventory quantity (only in stock / out of stock) |
| Every variant, SKU, price, compare-at price, weight | Cost per item |
| Images and variant images | Orders, sales and revenue |
| Collections | SEO title and meta description fields |
| Created, published and updated dates | Barcodes on most stores |

See the full column-by-column list in [Shopify product CSV fields](shopify-product-csv-fields.md).

## Is it OK to scrape a Shopify store?

The feed is public, but the content in it is not free to reuse. Product photos and descriptions are normally copyrighted by the store or its supplier. Research, price monitoring and migrating your own store are common, low-risk uses; copying another brand's catalog and photos into your store is not. Read the store's terms and your local law.

## FAQ

**Does this Shopify scraper work on every store?**
On most. A few stores disable `products.json`, use a headless front end or block bots; the tool reports a clear error for those.

**How many products can it export?**
The whole public catalog. Shopify's feed is paginated 250 products at a time and the tool keeps going until the store has no more.

**Can I export to Excel?**
Yes, the `-products.csv` file opens directly in Excel and Google Sheets. See [export Shopify products to Excel](export-shopify-products-to-excel.md).

---

Related: [Shopify image downloader](shopify-image-downloader.md) · [OrbiTags Shopify product scraper](https://orbitags.com/extension/shopify-product-scraper) · [Copy products from another Shopify store](https://orbitags.com/extension/copy-products-from-shopify-store) · [Export products from any Shopify store (OrbiTags blog)](https://blog.orbitags.com/export-products-from-any-shopify-store)
