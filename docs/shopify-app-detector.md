---
title: Shopify App Detector - Find What Apps Any Shopify Store Uses
description: Free Shopify app detector. See which reviews, email, upsell, subscription, loyalty and support apps a Shopify store runs, plus its Meta, TikTok and Google pixels.
---

# Shopify App Detector: Find What Apps Any Shopify Store Uses

Most Shopify apps load a script from their own domain, so you can spot them in the page source. Search the source for hosts like `klaviyo.com`, `judge.me` or `rebuyengine.com` and you know the store uses Klaviyo, Judge.me and Rebuy. A **Shopify app detector** automates that check against a list of known apps.

## Method 1: search the page source by hand

1. Open the store and press `Ctrl+U` (Windows) or `Cmd+Option+U` (Mac).
2. Search for these hosts:

| Search for | App | Category |
| --- | --- | --- |
| `klaviyo` | Klaviyo | Email and SMS |
| `judge.me` | Judge.me | Reviews |
| `yotpo` | Yotpo | Reviews, loyalty |
| `okendo` | Okendo | Reviews |
| `loox` | Loox | Photo reviews |
| `rebuyengine` | Rebuy | Upsell and cross-sell |
| `recharge` | Recharge | Subscriptions |
| `smile.io` | Smile | Loyalty |
| `gorgias` | Gorgias | Support |
| `pagefly` / `gempages` / `shogun` | Page builders | Landing pages |
| `afterpay` / `klarna` / `sezzle` | Buy now, pay later | Payments |
| `/extensions/` | Any app embed served from Shopify's CDN; the folder name is the app | Various |

3. For pixels, search for `fbq(` (Meta), `ttq.` (TikTok), `gtag/js?id=G-` (GA4) and `GTM-` (Google Tag Manager).

## Method 2: the free command-line Shopify app detector

[shopify-spy-tool](https://github.com/chandandadhekar-cloud/shopify-spy-tool) checks the homepage against 75+ app signatures and 14 tracking pixels:

```bash
pip install git+https://github.com/chandandadhekar-cloud/shopify-spy-tool
shopify-spy apps allbirds.com
```

```text
Email & SMS: Attentive
Privacy & cookies: Consentmo GDPR, OneTrust
Product page: Back in Stock (Klaviyo/Notify)
Returns: Loop Returns
Tracking pixels: Google Tag Manager, Microsoft Clarity, Triple Whale, Elevar
```

Use `--json` to collect results for many stores, then count which apps your niche's leaders have in common.

## Method 3: one click in Chrome

[OrbiTags for Chrome](https://chromewebstore.google.com/detail/orbitags-shopify-product/ccbmjjcmoaiiebhodnmjekhbmgcakjhb?utm_source=github&utm_medium=docs&utm_campaign=app-detector) lists a store's apps grouped by category, its theme and tracking pixels from the toolbar, and can alert you when a tracked competitor adds or removes an app.

## What an app detector cannot see

- **Apps with no storefront code**: inventory, accounting, shipping label and admin-only apps never touch the storefront.
- **Apps that only load on some pages**: a size chart may only load on product pages, a cart upsell only in the cart. Check those pages' source too.
- **Checkout apps**: Shopify checkout extensions run on Shopify's checkout domain, not the store page.

So treat the result as "apps the store visibly runs", not a full list.

## Why spy on a store's apps

- **Dropshippers and store owners**: copy the stack of a store that already converts in your niche instead of testing apps one by one.
- **Agencies and freelancers**: a store missing reviews or email capture is a warm lead for your services.
- **App developers**: find stores running a competitor's app.

## FAQ

**Is there a free Shopify app detector?**
Yes. shopify-spy-tool is free and open source, and the manual page-source check costs nothing.

**How accurate is app detection?**
Matches are reliable when the app's script host appears in the page. Misses are more common than false matches, because some apps load late or only on certain pages.

---

Related: [Shopify theme detector](shopify-theme-detector.md) · [Shopify scraper](shopify-scraper.md) · [OrbiTags theme and app detector](https://orbitags.com/extension/shopify-theme-app-detector) · [What apps is this Shopify store using? (OrbiTags blog)](https://blog.orbitags.com/what-apps-is-this-shopify-store-using)
