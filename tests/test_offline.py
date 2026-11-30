"""Offline tests: no network needed. Run with `python -m unittest`."""

import csv
import os
import tempfile
import unittest

from shopify_spy_tool.detect import detect_apps, detect_pixels, detect_theme
from shopify_spy_tool.export import SHOPIFY_COLUMNS, shopify_rows, spreadsheet_rows, write_csv
from shopify_spy_tool.http import normalize_store_url, product_handle_from_url

PRODUCT = {
    "id": 1, "title": "Wool Runner", "handle": "wool-runner", "body_html": "<p>Soft</p>",
    "vendor": "Acme", "product_type": "Shoes", "tags": ["wool", "sale"],
    "options": [{"name": "Size", "values": ["8", "9"]}, {"name": "Color", "values": ["Grey"]}],
    "variants": [
        {"id": 11, "title": "8 / Grey", "option1": "8", "option2": "Grey", "option3": None, "sku": "WR-8",
         "price": "80.00", "compare_at_price": "100.00", "grams": 500, "available": True,
         "requires_shipping": True, "taxable": True, "featured_image": {"src": "https://cdn/x8.jpg"}},
        {"id": 12, "title": "9 / Grey", "option1": "9", "option2": "Grey", "option3": None, "sku": "WR-9",
         "price": "80.00", "compare_at_price": None, "grams": 500, "available": False,
         "requires_shipping": True, "taxable": True, "featured_image": None},
    ],
    "images": [{"id": 100, "src": "https://cdn/a.jpg", "position": 1},
               {"id": 101, "src": "https://cdn/b.jpg", "position": 2},
               {"id": 102, "src": "https://cdn/c.jpg", "position": 3}],
}

HTML = """<script>Shopify.theme = {"name":"My Dawn copy","id":123,"schema_name":"Dawn",
"schema_version":"15.2.0","theme_store_id":887,"role":"main"};</script>
<script src="https://static.klaviyo.com/onsite/js/klaviyo.js"></script>
<script src="https://cdn.judge.me/widget.js"></script>
<script src="https://connect.facebook.net/en_US/fbevents.js"></script>
<script src="https://cdn.shopify.com/extensions/0a1b2c3d-1111-2222-3333-444455556666/super-bundles-12/assets/app.js"></script>
"""


class ExportTests(unittest.TestCase):
    def test_shopify_rows_layout(self):
        rows = shopify_rows(PRODUCT)
        self.assertEqual(len(rows), 3)  # 2 variants + 1 leftover image
        first, second, image_row = rows
        self.assertEqual(first["Title"], "Wool Runner")
        self.assertEqual(first["Option1 Name"], "Size")
        self.assertEqual(first["Option2 Name"], "Color")
        self.assertEqual(first["Variant Compare At Price"], "100.00")
        self.assertEqual(first["Variant Image"], "https://cdn/x8.jpg")
        self.assertEqual(first["Status"], "draft")
        self.assertEqual(first["Published"], "FALSE")
        self.assertEqual(second["Title"], "")
        self.assertEqual(second["Option1 Value"], "9")
        self.assertEqual(image_row["Image Src"], "https://cdn/c.jpg")
        self.assertEqual(image_row["Image Position"], 3)
        self.assertTrue(all(r["Handle"] == "wool-runner" for r in rows))

    def test_single_variant_gets_default_title_option(self):
        product = dict(PRODUCT, options=[], variants=[dict(PRODUCT["variants"][0], option1="Default Title")])
        row = shopify_rows(product)[0]
        self.assertEqual(row["Option1 Name"], "Title")
        self.assertEqual(row["Option1 Value"], "Default Title")

    def test_spreadsheet_discount(self):
        rows = spreadsheet_rows(PRODUCT, "https://acme.com")
        self.assertEqual(rows[0]["discount_pct"], 20.0)
        self.assertEqual(rows[1]["discount_pct"], "")
        self.assertEqual(rows[0]["product_url"], "https://acme.com/products/wool-runner")

    def test_split_keeps_products_together(self):
        products = [dict(PRODUCT, handle=f"p{i}", body_html="x" * 4000) for i in range(30)]
        rows = [r for p in products for r in shopify_rows(p)]
        with tempfile.TemporaryDirectory() as tmp:
            files = write_csv(os.path.join(tmp, "out.csv"), SHOPIFY_COLUMNS, rows, split_mb=0.02)
            self.assertGreater(len(files), 1)
            handles_per_file = []
            for f in files:
                self.assertLessEqual(os.path.getsize(f), 0.02 * 1024 * 1024 + 10000)
                with open(f, encoding="utf-8") as fh:
                    handles_per_file.append({r["Handle"] for r in csv.DictReader(fh)})
            for a in range(len(handles_per_file)):
                for b in range(a + 1, len(handles_per_file)):
                    self.assertFalse(handles_per_file[a] & handles_per_file[b])

    def test_single_part_has_no_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = write_csv(os.path.join(tmp, "out.csv"), SHOPIFY_COLUMNS, shopify_rows(PRODUCT), split_mb=15)
            self.assertEqual([os.path.basename(f) for f in files], ["out.csv"])


class DetectTests(unittest.TestCase):
    def test_theme(self):
        theme = detect_theme(HTML)
        self.assertEqual(theme["base_theme"], "Dawn")
        self.assertEqual(theme["version"], "15.2.0")
        self.assertTrue(theme["custom_or_renamed"])
        self.assertEqual(theme["theme_store_url"], "https://themes.shopify.com/themes/dawn")

    def test_no_theme(self):
        self.assertEqual(detect_theme("<html></html>"), {})

    def test_apps_and_pixels(self):
        names = {a["name"] for a in detect_apps(HTML)}
        self.assertIn("Klaviyo", names)
        self.assertIn("Judge.me Product Reviews", names)
        self.assertIn("super bundles (app embed)", names)
        self.assertIn("Meta (Facebook) Pixel", detect_pixels(HTML))


class UrlTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize_store_url("Allbirds.com/products/x"), "https://allbirds.com")
        self.assertEqual(normalize_store_url("http://shop.example.com/"), "https://shop.example.com")

    def test_handle(self):
        self.assertEqual(product_handle_from_url("acme.com/products/wool-runner?variant=1"), "wool-runner")
        self.assertEqual(product_handle_from_url("acme.com/collections/x/products/y"), "y")
        self.assertIsNone(product_handle_from_url("acme.com"))


if __name__ == "__main__":
    unittest.main()
