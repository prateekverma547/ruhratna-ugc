#!/usr/bin/env python3
"""Scrape Ruhratna (WooCommerce) product pages.

Usage: python3 scraper.py <ruhratna-product-url>
"""

from __future__ import annotations

import io
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from PIL import Image

INPUT_DIR = Path(__file__).resolve().parent / "input"
OUTPUT_IMAGE = INPUT_DIR / "product.png"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

IMG_EXT_RE = re.compile(r"\.(?:jpe?g|png|webp|gif)(?:\?|$)", re.I)
SIZED_SUFFIX_RE = re.compile(r"-\d+x\d+(?=\.(?:jpe?g|png|webp|gif)$)", re.I)


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.netloc.replace("www.", "") != "ruhratna.com":
        raise ValueError(f"Not a ruhratna.com URL: {url}")
    if "/shop/" not in parsed.path:
        raise ValueError(f"Not a /shop/ product URL: {url}")


def fetch(url: str) -> tuple[str, BeautifulSoup]:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.text, BeautifulSoup(resp.text, "lxml")


def to_full_size(url: str) -> str:
    """Strip WooCommerce's `-WIDTHxHEIGHT` resize suffix to get the original."""
    return SIZED_SUFFIX_RE.sub("", url)


def iter_ld_nodes(soup: BeautifulSoup) -> Iterable[dict]:
    """Yield every dict node from every JSON-LD script, flattening @graph."""
    for script in soup.find_all("script", type="application/ld+json"):
        raw = script.string or script.get_text() or ""
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        stack = [data]
        while stack:
            node = stack.pop()
            if isinstance(node, list):
                stack.extend(node)
            elif isinstance(node, dict):
                yield node
                if "@graph" in node and isinstance(node["@graph"], list):
                    stack.extend(node["@graph"])


def find_product_node(soup: BeautifulSoup) -> dict | None:
    for node in iter_ld_nodes(soup):
        t = node.get("@type")
        types = t if isinstance(t, list) else [t]
        if "Product" in types:
            return node
    return None


def extract_name(soup: BeautifulSoup, product: dict | None) -> str | None:
    h1 = soup.select_one("h1.product_title") or soup.find("h1")
    if h1 and h1.get_text(strip=True):
        return h1.get_text(strip=True)
    if product and product.get("name"):
        return str(product["name"])
    return None


def extract_sku(soup: BeautifulSoup, html: str, product: dict | None) -> str | None:
    sku_el = soup.select_one(".sku")
    if sku_el and sku_el.get_text(strip=True):
        return sku_el.get_text(strip=True)

    if product and product.get("sku"):
        return str(product["sku"])

    meta = soup.select_one('meta[name="pm-dataLayer-meta"]')
    product_id = meta.get("content") if meta else None
    if product_id:
        m = re.search(
            r"pmwDataLayer\.products\[" + re.escape(product_id) + r"\]\s*=\s*(\{.*?\});",
            html,
            re.DOTALL,
        )
        if m:
            try:
                return str(json.loads(m.group(1)).get("sku") or "") or None
            except json.JSONDecodeError:
                pass
    return None


def _largest_from_srcset(srcset: str) -> str | None:
    """Pick the URL with the largest declared width from a srcset string."""
    best_url, best_w = None, -1
    for part in srcset.split(","):
        part = part.strip()
        if not part:
            continue
        bits = part.split()
        url = bits[0]
        width = -1
        if len(bits) > 1 and bits[1].endswith("w"):
            try:
                width = int(bits[1][:-1])
            except ValueError:
                width = -1
        if width > best_w:
            best_url, best_w = url, width
    return best_url


def extract_images_from_gallery(soup: BeautifulSoup) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()

    def add(url: str | None) -> None:
        if not url:
            return
        full = to_full_size(url)
        if full not in seen:
            seen.add(full)
            urls.append(full)

    for slide in soup.select(".wcsg-slide"):
        img = slide.find("img")
        if not img:
            continue
        srcset = img.get("data-srcset") or img.get("srcset")
        if srcset:
            add(_largest_from_srcset(srcset))
        else:
            add(img.get("data-src") or img.get("src"))

    if urls:
        return urls

    for node in soup.select(".woocommerce-product-gallery__image"):
        a = node.find("a")
        img = node.find("img")
        if a and a.get("href"):
            add(a["href"])
        elif img:
            add(
                img.get("data-large_image")
                or img.get("data-src")
                or img.get("src")
            )
    return urls


def extract_images(soup: BeautifulSoup, product: dict | None) -> list[str]:
    gallery = extract_images_from_gallery(soup)
    if gallery:
        return gallery

    if product and product.get("image"):
        raw = product["image"]
        items = raw if isinstance(raw, list) else [raw]
        out, seen = [], set()
        for item in items:
            url = item.get("url") if isinstance(item, dict) else item
            if isinstance(url, str) and IMG_EXT_RE.search(url):
                full = to_full_size(url)
                if full not in seen:
                    seen.add(full)
                    out.append(full)
        return out
    return []


def scrape(url: str) -> dict:
    validate_url(url)
    html, soup = fetch(url)
    product = find_product_node(soup)
    images = extract_images(soup, product)
    return {
        "url": url,
        "sku": extract_sku(soup, html, product),
        "name": extract_name(soup, product),
        "images": images,
        "main_image": images[0] if images else None,
    }


def reset_input_dir(path: Path) -> None:
    """Remove the input folder and recreate it empty so only one image lives there."""
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def download_as_png(image_url: str, dest: Path) -> None:
    resp = requests.get(image_url, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    with Image.open(io.BytesIO(resp.content)) as img:
        img.load()
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA" if "A" in img.mode else "RGB")
        img.save(dest, format="PNG")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 scraper.py <ruhratna-product-url>", file=sys.stderr)
        return 2

    url = sys.argv[1]
    try:
        data = scrape(url)
    except (ValueError, requests.RequestException) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    bar = "=" * 72
    print(bar)
    print(f"URL:         {data['url']}")
    print(f"Name:        {data['name']}")
    print(f"SKU:         {data['sku']}")
    print(f"Main image:  {data['main_image']}")
    print(f"Gallery:     {len(data['images'])} image(s)")
    for i, img in enumerate(data["images"], 1):
        print(f"   {i:>2}. {img}")
    print(bar)

    if not data["main_image"]:
        print("No main image found — nothing downloaded.", file=sys.stderr)
        return 1

    reset_input_dir(INPUT_DIR)
    try:
        download_as_png(data["main_image"], OUTPUT_IMAGE)
    except (requests.RequestException, OSError) as e:
        print(f"Error downloading image: {e}", file=sys.stderr)
        return 1

    size_kb = OUTPUT_IMAGE.stat().st_size / 1024
    print(f"Saved main image -> {OUTPUT_IMAGE} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
