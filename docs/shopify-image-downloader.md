---
title: Shopify Image Downloader - Download All Product Images From a Store
description: Download every product image from any Shopify store at full size, one folder per product or one ZIP. Manual URL trick, free CLI tool and a Chrome option.
---

# Shopify Image Downloader: Download All Product Images From a Store

Shopify serves product images from its CDN (`cdn.shopify.com`), and every image URL is listed in the store's public product feed. A **Shopify image downloader** collects those URLs and saves the files, at the original size.

## Method 1: one product, by hand

1. Open the product page and add `.json` to the URL: `https://allbirds.com/products/mens-tree-runners.json`
2. Every `"src"` under `"images"` is a full-size image. Open and save each one.

Tip: Shopify image URLs often carry a size such as `_800x` or `?width=800`. Remove it to get the original upload.

## Method 2: the whole store with one command

```bash
pip install git+https://github.com/chandandadhekar-cloud/shopify-spy-tool

shopify-spy images allbirds.com              # one folder per product
shopify-spy images allbirds.com --zip        # a single ZIP
shopify-spy images allbirds.com -c womens    # one collection only
shopify-spy images allbirds.com --limit 20   # first 20 products
```

Files are named by product handle and image position, for example `mens-tree-runners/01.jpg`, so they line up with the `Image Position` column of the [Shopify CSV export](shopify-scraper.md). Re-running skips files you already have.

## Method 3: ZIP from Chrome

[OrbiTags for Chrome](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=docs&utm_campaign=image-downloader) downloads all product images of a store, or of a filtered set of products, as one ZIP from the toolbar.

## Can you reuse the images?

Usually not without permission. Product photos are copyrighted by whoever shot them, often the brand or its supplier. Downloading for research, mood boards or migrating your own store is common; putting another brand's photos on your store can get your listings and ads taken down. If you dropship, ask your supplier for their image rights or shoot your own.

## FAQ

**Are the images full resolution?**
Yes. The feed lists the original upload, not a resized thumbnail.

**Can I download variant images?**
Yes. Variant images are part of the product's image list, so they are included.

---

Related: [Shopify scraper](shopify-scraper.md) · [Shopify product CSV fields](shopify-product-csv-fields.md) · [Merchant Center 500x500 image requirement (OrbiTags blog)](https://blog.orbitags.com/merchant-center-500x500-image-requirement)
