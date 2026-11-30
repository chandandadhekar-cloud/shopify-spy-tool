---
title: Shopify Product CSV Fields - Which Columns a Store Export Can Fill
description: Every Shopify product CSV column explained, what each one means, an example, and which ones can be filled when you export products from another Shopify store.
---

# Shopify Product CSV Fields: Which Columns an Export Can Fill

Shopify's product CSV has one row per variant and one extra row per additional image, all linked by `Handle`. When you export products from a store you do not own, only the fields in its public feed can be filled. This table shows each column, what it means and what [shopify-spy-tool](https://github.com/chandandadhekar-cloud/shopify-spy-tool) writes. Official reference: [Shopify Help Center, using CSV files](https://help.shopify.com/en/manual/products/import-export/using-csv).

| Column | Meaning | Filled by the export |
| --- | --- | --- |
| Handle | Unique product ID used in the URL; links all rows of a product | Yes |
| Title | Product name (first row only) | Yes |
| Body (HTML) | Description as HTML | Yes |
| Vendor | Brand or supplier | Yes |
| Product Category | Shopify Standard Product Taxonomy category | Empty (not public) |
| Type | The store's own product type | Yes |
| Tags | Comma-separated tags | Yes |
| Published | Visible on the Online Store | `FALSE` unless `--status active` |
| Option1/2/3 Name | Option names, e.g. Size, Color | Yes |
| Option1/2/3 Value | The variant's value for each option | Yes |
| Variant SKU | SKU | Yes, when the store sets one |
| Variant Grams | Weight in grams | Yes |
| Variant Inventory Tracker | Which system tracks stock | Empty, so Shopify does not track it until you set it |
| Variant Inventory Qty | Units in stock | Empty (quantities are private) |
| Variant Inventory Policy | Sell when out of stock: `deny` or `continue` | `deny` |
| Variant Fulfillment Service | Who fulfils | `manual` |
| Variant Price | Price | Yes |
| Variant Compare At Price | "Was" price for sales | Yes, when on sale |
| Variant Requires Shipping | Physical product | Yes |
| Variant Taxable | Charge tax | Yes |
| Variant Barcode | GTIN, UPC, EAN | Empty on most stores |
| Image Src | Image URL | Yes, every image |
| Image Position | Order of the image | Yes |
| Image Alt Text | Alt text | Yes, when the store sets it |
| Gift Card | Is a gift card | `FALSE` |
| SEO Title / SEO Description | Search listing text | Empty (not in the feed) |
| Variant Image | Image for this variant | Yes |
| Variant Weight Unit | Unit for display | `g` |
| Cost per item | Your cost | Empty (private) |
| Status | `active`, `draft` or `archived` | `draft` by default |

## How rows fit together

```text
Handle        Title        Option1 Value  Variant Price  Image Src   Image Position
wool-runner   Wool Runner  8              80.00          a.jpg       1
wool-runner                9              80.00          b.jpg       2
wool-runner                                              c.jpg       3
```

Row 1 carries the product fields. Each other variant gets its own row with only the variant fields. Images beyond the number of variants get rows with only `Handle`, `Image Src` and `Image Position`.

## Common import errors

- **File too large**: Shopify rejects CSV files over 15 MB. `shopify-spy export` splits big exports into parts automatically.
- **Duplicate handle**: a product with that handle already exists in your store. Shopify updates it if you tick "Overwrite products with matching handles".
- **Encoding**: save as UTF-8 if you edit in Excel, or accents and symbols break.

More fixes: [Shopify product CSV import errors (OrbiTags blog)](https://blog.orbitags.com/shopify-product-csv-import-errors).

## No-code option

[OrbiTags for Chrome](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=docs&utm_campaign=csv-fields) writes the same Shopify CSV from any public store, plus WooCommerce CSV and JSON, and can split large exports under the 15 MB limit.

---

Related: [Shopify scraper](shopify-scraper.md) · [Export Shopify products to Excel](export-shopify-products-to-excel.md) · [Import products to Shopify](https://orbitags.com/extension/import-to-shopify)
