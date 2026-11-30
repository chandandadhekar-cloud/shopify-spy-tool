"""Detect a Shopify store's theme, apps and tracking pixels from its public homepage HTML."""

from __future__ import annotations

import json
import re

# Each signature: (app name, category, list of regex patterns searched in the page HTML).
# Patterns match script/CDN hosts or global objects that the app injects into the storefront.
APP_SIGNATURES: list[tuple[str, str, list[str]]] = [
    # Reviews
    ("Judge.me Product Reviews", "Reviews", [r"judge\.me", r"judgeme"]),
    ("Yotpo Reviews", "Reviews", [r"staticw2\.yotpo\.com", r"yotpo\.com"]),
    ("Okendo Reviews", "Reviews", [r"okendo\.io", r"okeReviews"]),
    ("Loox Photo Reviews", "Reviews", [r"loox\.io", r"loox\.app"]),
    ("Stamped.io Reviews", "Reviews", [r"stamped\.io"]),
    ("Reviews.io", "Reviews", [r"reviews\.io", r"reviewsio"]),
    ("Fera Reviews", "Reviews", [r"fera\.ai"]),
    ("Junip Reviews", "Reviews", [r"junip\.co"]),
    ("Trustpilot", "Reviews", [r"trustpilot\.com"]),
    ("Ali Reviews", "Reviews", [r"alireviews", r"fireapps\.io"]),
    # Email / SMS marketing
    ("Klaviyo", "Email & SMS", [r"klaviyo\.com", r"_learnq"]),
    ("Omnisend", "Email & SMS", [r"omnisend\.com", r"omnisnippet"]),
    ("Privy", "Email & SMS", [r"privy\.com", r"widget\.privy"]),
    ("Attentive", "Email & SMS", [r"attn\.tv", r"attentivemobile"]),
    ("Postscript", "Email & SMS", [r"postscript\.io"]),
    ("Mailchimp", "Email & SMS", [r"chimpstatic\.com", r"list-manage\.com"]),
    ("Shopify Forms", "Email & SMS", [r"shopify-forms", r"forms\.shopifyapps\.com"]),
    ("Justuno", "Pop-ups", [r"justuno\.com"]),
    ("Wisepops", "Pop-ups", [r"wisepops\.com"]),
    ("Sumo", "Pop-ups", [r"sumo\.com/", r"load\.sumo"]),
    # Upsell, bundles, search
    ("Rebuy", "Upsell & cross-sell", [r"rebuyengine\.com"]),
    ("ReConvert", "Upsell & cross-sell", [r"reconvert"]),
    ("Frequently Bought Together (Code Black Belt)", "Upsell & cross-sell", [r"codeblackbelt"]),
    ("Bold Product Options / Bold Apps", "Upsell & cross-sell", [r"boldapps\.net", r"boldcommerce"]),
    ("UpCart", "Cart", [r"upcart", r"aftersell"]),
    ("Searchanise", "Search & filters", [r"searchanise"]),
    ("Boost AI Search & Filter", "Search & filters", [r"boost-pfs", r"boostcommerce", r"bc-sf-filter"]),
    ("Algolia", "Search & filters", [r"algolia"]),
    ("Klevu", "Search & filters", [r"klevu"]),
    # Loyalty / referrals
    ("Smile.io", "Loyalty & rewards", [r"smile\.io", r"smile-shopify"]),
    ("LoyaltyLion", "Loyalty & rewards", [r"loyaltylion"]),
    ("Yotpo Loyalty (Swell)", "Loyalty & rewards", [r"swellrewards", r"yotpo-loyalty"]),
    ("Rivo", "Loyalty & rewards", [r"rivo\.io"]),
    ("ReferralCandy", "Loyalty & rewards", [r"referralcandy"]),
    # Subscriptions
    ("Recharge Subscriptions", "Subscriptions", [r"rechargepayments\.com", r"rechargecdn", r"recharge-"]),
    ("Skio", "Subscriptions", [r"skio\.com"]),
    ("Seal Subscriptions", "Subscriptions", [r"sealsubscriptions"]),
    ("Appstle Subscriptions", "Subscriptions", [r"appstle"]),
    ("Loop Subscriptions", "Subscriptions", [r"loopsubscriptions"]),
    # Buy now, pay later
    ("Afterpay", "Buy now, pay later", [r"afterpay"]),
    ("Klarna On-Site Messaging", "Buy now, pay later", [r"klarna"]),
    ("Affirm", "Buy now, pay later", [r"affirm\.com", r"cdn1\.affirm"]),
    ("Sezzle", "Buy now, pay later", [r"sezzle"]),
    ("Shop Pay Installments", "Buy now, pay later", [r"shop-pay-installments", r"shopify-installments"]),
    # Support / chat
    ("Gorgias", "Customer support", [r"gorgias"]),
    ("Tidio", "Customer support", [r"tidio"]),
    ("Zendesk", "Customer support", [r"zdassets\.com", r"zendesk"]),
    ("Re:amaze", "Customer support", [r"reamaze"]),
    ("Shopify Inbox", "Customer support", [r"shopify-chat", r"shopifyChat", r"inbox-chat"]),
    ("Intercom", "Customer support", [r"intercom\.io", r"intercomcdn"]),
    ("Richpanel", "Customer support", [r"richpanel"]),
    # Page builders
    ("PageFly", "Page builder", [r"pagefly"]),
    ("GemPages", "Page builder", [r"gempages", r"gem-page"]),
    ("Shogun", "Page builder", [r"shogun", r"getshogun"]),
    ("Zipify Pages", "Page builder", [r"zipify"]),
    ("Replo", "Page builder", [r"replo"]),
    # Shipping, returns, trust
    ("AfterShip", "Shipping & tracking", [r"aftership"]),
    ("Route", "Shipping & tracking", [r"route\.com", r"routeapp"]),
    ("Loop Returns", "Returns", [r"loopreturns"]),
    ("Narvar", "Shipping & tracking", [r"narvar"]),
    ("Order Protection / Corso", "Shipping & tracking", [r"corso", r"orderprotection"]),
    ("Weglot", "Translation", [r"weglot"]),
    ("Langify", "Translation", [r"langify"]),
    ("Globo / GloboApps", "Product options", [r"globo", r"globosoftware"]),
    ("Infinite Options (ShopPad)", "Product options", [r"shoppad"]),
    ("Hextom", "Marketing", [r"hextom"]),
    ("Vitals", "Marketing", [r"vitals\.co", r"vitals\.app"]),
    ("Instafeed", "Social", [r"instafeed"]),
    ("Foursixty", "Social", [r"foursixty"]),
    ("Elfsight widgets", "Social", [r"elfsight"]),
    ("Kiwi Size Chart", "Product page", [r"kiwisizing"]),
    ("Back in Stock (Klaviyo/Notify)", "Product page", [r"back-in-stock", r"backinstock"]),
    ("Accessibe", "Accessibility", [r"accessibe", r"acsbapp"]),
    ("UserWay", "Accessibility", [r"userway"]),
    ("Pandectes GDPR", "Privacy & cookies", [r"pandectes"]),
    ("Consentmo GDPR", "Privacy & cookies", [r"consentmo", r"gdpr-legal-cookie"]),
    ("OneTrust", "Privacy & cookies", [r"onetrust", r"cookielaw\.org"]),
    ("Cookiebot", "Privacy & cookies", [r"cookiebot"]),
]

PIXEL_SIGNATURES: list[tuple[str, list[str]]] = [
    ("Meta (Facebook) Pixel", [r"connect\.facebook\.net", r"fbq\("]),
    ("Google Analytics 4", [r"gtag/js\?id=G-", r"\bG-[A-Z0-9]{6,}\b"]),
    ("Google Tag Manager", [r"googletagmanager\.com/gtm\.js", r"\bGTM-[A-Z0-9]{4,}\b"]),
    ("Google Ads", [r"\bAW-\d{6,}\b", r"googleadservices"]),
    ("TikTok Pixel", [r"analytics\.tiktok\.com", r"ttq\."]),
    ("Pinterest Tag", [r"pintrk", r"s\.pinimg\.com/ct"]),
    ("Snapchat Pixel", [r"sc-static\.net", r"snaptr\("]),
    ("Microsoft Clarity", [r"clarity\.ms"]),
    ("Hotjar", [r"hotjar"]),
    ("Microsoft Ads (UET)", [r"bat\.bing\.com"]),
    ("Reddit Pixel", [r"redditstatic\.com", r"rdt\("]),
    ("Triple Whale", [r"triplewhale", r"triplepixel"]),
    ("Northbeam", [r"northbeam"]),
    ("Elevar", [r"getelevar", r"elevar"]),
]

_THEME_RE = re.compile(r"Shopify\.theme\s*=\s*(\{.*?\})\s*;", re.S)


def detect_theme(html: str) -> dict:
    """Read the `Shopify.theme` object every Online Store 2.0 storefront prints.

    `schema_name` is the theme the store started from (for example "Dawn"), even when the
    merchant renamed their copy. `theme_store_id` links to the Shopify Theme Store listing.
    """
    match = _THEME_RE.search(html)
    if not match:
        return {}
    try:
        data = json.loads(match.group(1))
    except json.JSONDecodeError:
        return {}
    result = {
        "name": data.get("name"),
        "base_theme": data.get("schema_name"),
        "version": data.get("schema_version"),
        "theme_store_id": data.get("theme_store_id"),
        "theme_id": data.get("id"),
    }
    if data.get("theme_store_id"):
        slug = re.sub(r"[^a-z0-9]+", "-", str(data.get("schema_name") or "").lower()).strip("-")
        if slug:
            result["theme_store_url"] = f"https://themes.shopify.com/themes/{slug}"
    result["custom_or_renamed"] = bool(
        data.get("name") and data.get("schema_name") and data["name"].lower() != str(data["schema_name"]).lower()
    )
    return result


def detect_apps(html: str) -> list[dict]:
    lower = html.lower()
    found = []
    for name, category, patterns in APP_SIGNATURES:
        if any(re.search(p.lower(), lower) for p in patterns):
            found.append({"name": name, "category": category})
    # App embeds served from Shopify's extension CDN: cdn.shopify.com/extensions/<uuid>/<app-slug>-<ver>/
    known = {a["name"].lower() for a in found}
    for slug in sorted(set(re.findall(r"/extensions/[0-9a-f-]{36}/([a-z0-9-]+?)-\d", lower))):
        label = slug.replace("-", " ").strip()
        if label and not any(label.split()[0] in k for k in known):
            found.append({"name": f"{label} (app embed)", "category": "Other (app embed)"})
    return found


def detect_pixels(html: str) -> list[str]:
    return [name for name, patterns in PIXEL_SIGNATURES if any(re.search(p, html) for p in patterns)]


def group_by_category(apps: list[dict]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for app in apps:
        grouped.setdefault(app["category"], []).append(app["name"])
    return dict(sorted(grouped.items()))
