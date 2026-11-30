"""shopify-spy-tool: research any public Shopify store from the command line.

Export a store's products to a Shopify-ready CSV, download its images, and detect its
theme, apps and tracking pixels. Standard library only.
"""

from .detect import detect_apps, detect_pixels, detect_theme
from .http import Client, FetchError
from .store import Store

__version__ = "1.0.0"
__all__ = ["Store", "Client", "FetchError", "detect_theme", "detect_apps", "detect_pixels", "__version__"]
