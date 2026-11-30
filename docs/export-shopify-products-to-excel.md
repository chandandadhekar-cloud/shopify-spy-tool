---
title: Export Shopify Products to Excel or Google Sheets (Any Store)
description: Export any Shopify store's products to Excel or Google Sheets with prices, discounts, stock status and links, then sort and filter to find best sellers and price gaps.
---

# Export Shopify Products to Excel or Google Sheets

To export Shopify products to Excel, pull the store's public catalog, flatten it to one row per variant and open the CSV in Excel. Your own store has an export button in the admin; for any other store, use the steps below.

## Your own store: the built-in export

In your Shopify admin go to **Products → Export**, choose **All products** and **CSV for Excel, Numbers, or other spreadsheet programs**. Shopify emails you the file. Docs: [Shopify Help Center, exporting products](https://help.shopify.com/en/manual/products/import-export/export-products).

## Any other store: export with one command

```bash
pip install git+https://github.com/chandandadhekar-cloud/shopify-spy-tool
shopify-spy export allbirds.com -f spreadsheet
```

This writes `output/allbirds.com-<date>-products.csv` with one row per variant:

| Column | Example | Use it for |
| --- | --- | --- |
| `title`, `variant_title` | Wool Runner, 9 / Grey | Product and size/colour |
| `vendor`, `product_type`, `tags` | Allbirds, Shoes | Grouping with pivot tables |
| `price`, `compare_at_price` | 80.00, 100.00 | Price research |
| `discount_pct` | 20.0 | Spotting what is on sale and how deep |
| `available` | True | Stock status (Shopify does not make quantities public) |
| `sku`, `grams` | WR-9, 500 | Matching to suppliers |
| `image`, `product_url` | links | Quick visual checks |
| `created_at`, `published_at` | dates | Launch timeline |

## Open it in Excel or Google Sheets

- **Excel**: Data → From Text/CSV, choose the file, make sure File origin is **UTF-8** so accents and symbols are right, then Load.
- **Google Sheets**: File → Import → Upload, Separator type: Comma.

## Five useful views to build

1. **Price ladder**: pivot `product_type` by min, average and max `price`.
2. **Discount depth**: filter `discount_pct` > 0 and sort descending to see the store's promo strategy.
3. **Launch cadence**: count products by month of `published_at`.
4. **Out of stock**: filter `available` = FALSE. Sold-out variants on a big store can hint at what sells.
5. **Vendor mix**: pivot by `vendor` on multi-brand stores.

## No-code option

[OrbiTags for Chrome](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=docs&utm_campaign=export-to-excel) exports a store's products to CSV or JSON from your browser, with filters for collection, vendor, type, on sale and out of stock, and shows pricing, discounts and stock trends over time.

## FAQ

**Can I see inventory quantities?**
No. Shopify only exposes whether a variant is available, not how many units are left.

**Why do some rows have no compare-at price?**
The product is not on sale. `compare_at_price` is only set when the store shows a "was" price.

---

Related: [Shopify scraper](shopify-scraper.md) · [Shopify product CSV fields](shopify-product-csv-fields.md) · [How to estimate Shopify store revenue (OrbiTags blog)](https://blog.orbitags.com/how-to-estimate-shopify-store-revenue)
