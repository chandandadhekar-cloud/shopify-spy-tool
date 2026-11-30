---
title: Shopify Theme Detector - What Shopify Theme Is This Store Using?
description: Free Shopify theme detector. Find the theme any Shopify store uses, the theme it was built from and its version, by hand in 30 seconds or with one command.
---

# Shopify Theme Detector: What Shopify Theme Is This Store Using?

You can find the theme of any Shopify store in about 30 seconds: open the page source and search for `Shopify.theme`. That object holds the theme's name, the theme it was built from and its version. Below are the manual way, a free command-line **Shopify theme detector**, and a one-click option.

## Method 1: read `Shopify.theme` in the page source

1. Open the store's homepage in Chrome.
2. Press `Ctrl+U` (Windows) or `Cmd+Option+U` (Mac) to view the source.
3. Press `Ctrl+F` and search for `Shopify.theme`.

You will find a line like this:

```js
Shopify.theme = {"name":"Main Theme - Copy","id":1234567,"schema_name":"Dawn","schema_version":"15.2.0","theme_store_id":887,"role":"main"};
```

| Field | What it tells you |
| --- | --- |
| `name` | What the merchant called their copy. Often renamed, so do not trust it alone. |
| `schema_name` | The theme the store was built from, for example `Dawn`, `Prestige` or `Impulse`. This is the answer you usually want. |
| `schema_version` | The theme version. An old version can mean the store has not updated in a while. |
| `theme_store_id` | Set when the theme came from the Shopify Theme Store. Empty (`null`) usually means a custom or agency-built theme. |

If `name` and `schema_name` differ, the store is running a renamed or customised copy of `schema_name`.

## Method 2: the free command-line Shopify theme detector

[shopify-spy-tool](https://github.com/chandandadhekar-cloud/shopify-spy-tool) reads the same object for you and prints a clean answer:

```bash
pip install git+https://github.com/chandandadhekar-cloud/shopify-spy-tool
shopify-spy theme allbirds.com
```

```text
name               [DNAM Theme July 2026]
base theme         allbirds-theme
version            1.231.12
theme store id     None
custom or renamed  True
```

Add `--json` to feed the result into a spreadsheet or script. To check a list of competitors:

```bash
for s in allbirds.com gymshark.com kith.com; do shopify-spy theme "$s" --json; done
```

## Method 3: one click in Chrome

[OrbiTags for Chrome](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=docs&utm_campaign=theme-detector) shows the theme, its version and the store's apps when you click the toolbar icon on any Shopify store, and alerts you when a store you track changes its theme.

## When the theme detector finds nothing

- **The site is not on Shopify.** Check with `shopify-spy info <store>`: it prints the store's `myshopify.com` domain if it is Shopify.
- **The store is headless** (Hydrogen or a custom front end). There is no theme to detect; the storefront is a separate app.
- **The store blocks bots.** Open the source in your own browser (Method 1); it still works there.

## FAQ

**Can I buy the same theme a store uses?**
If `theme_store_id` is set, yes: search the Shopify Theme Store for the `schema_name`. If it is empty, the theme is custom or bought elsewhere, and the base might still be a public theme you can start from.

**Why does the theme name say "Copy" or a date?**
Merchants duplicate their theme before editing it. The copy keeps the original's `schema_name`, which is why that field is the reliable one.

**Is it legal to check a store's theme?**
Yes. The theme name is printed in the public page source for every visitor.

---

Related: [Shopify app detector](shopify-app-detector.md) · [Shopify scraper](shopify-scraper.md) · [OrbiTags theme and app detector](https://orbitags.com/extension/shopify-theme-app-detector) · [What Shopify theme is this? (OrbiTags blog)](https://blog.orbitags.com/what-shopify-theme-is-this)
