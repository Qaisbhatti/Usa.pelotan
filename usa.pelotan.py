import requests
from bs4 import BeautifulSoup
import json
import logging
import time
import os
import csv
import re
from datetime import datetime, timedelta

logging.basicConfig(
    filename="usa.peloton.log",
    filemode="w",
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)-15s %(message)s Line:%(lineno)d",
    datefmt="%Y-%m-%d %H:%M:%S",
)

BASE_URL = "https://usa.pelotan.cc"

COOKIES = {
    "localization": "US",
    "cart_currency": "USD",
    "_shopify_y": "5a20e899-c832-474b-9e2c-34af72a18581",
    "_shopify_analytics": ":AZ2GtznqAAEA1ze_tlGCoxtcADDiz6-nvNidRN-l2HRE6d0aGjY9OVp6MpXssYQ2FU1B_CUfPKCobr-MfVLO6AJwjy3unxkHp515Pb4:",
    "__kla_id": "eyJjaWQiOiJNV0poTkdKbVlURXRZVEZpWXkwME1HRTVMVGd3T0RNdE5EVXpNek14TURjNE5tWXgiLCJzaG9waWZ5X2xvY2FsZSI6ImVuLVVTIiwic2hvcGlmeV9sYW5ndWFnZSI6ImVuIiwic2hvcGlmeV9jb3VudHJ5IjoiVVMiLCJzaG9waWZ5X2N1cnJlbmN5X2NvZGUiOiJVU0QifQ==",
    "cart": "hWNAyXL9djkNIKbO4NZGkRF5%3Fkey%3D5ed2a8da17f46787d904deb21861ecea",
    "_ga": "GA1.1.2031725603.1776081651",
    "shopify_client_id": "5a20e899-c832-474b-9e2c-34af72a18581",
    "_shopify_marketing": ":AZ2GtznqAAEAjw_tDRRN-3jW_E19vvWeZots5getzijZeUI6aCtwp2bqdfvc4fznvnRceglYcSkxwlT6ujO1PDlxh2umc17Tcc_4N9SFghPgJN9snjs:",
    "_gcl_au": "1.1.2080885762.1776081653",
    "_clck": "1iekg6r%5E2%5Eg58%5E0%5E2294",
    "shopify_recently_viewed": "pelotan-4oz-spray-white-jersey-edition",
    "_clsk": "1bpweov%5E1776247829636%5E3%5E1%5Ev.clarity.ms%2Fcollect",
    "_ga_QHM56QWH08": "GS2.1.s1776251392$o3$g0$t1776251392$j60$l0$h936847844",
    "_ga_146C0PZB5D": "GS2.1.s1776251392$o3$g0$t1776251392$j60$l0$h0",
    "_shopify_s": "7112a32e-49d3-44cb-8b18-7fb5630c41b3",
    "_shopify_essential": ":AZ2Gtzd4AAEAzr6QuBHmZZycz0z9BLRs9s3LYDLMOc69h5cHYUDB3JKgSltBmWZe0tRXxSeauBqIUnnSTbC-bdq1CKKmfYQdwZwupdfmBH8N1kedCTvLUo-kNwBtyhDEbdv8fSFMoMT-aJvwZhrkpLVhh3P6VmaOvC7HVMGh73nf6W9Ye6UcquecxZt2cSPYqcZ1YnRD8oh1ivpZmXg-DSRS_r9QzxR2JMR0vv9J1mJ4bMl4QfZH4zuLu9-oRvNryvwYeZ2iEV7jp3wE8Z6eL-UY21F8xAzII3zp0b-YiDaVCA_XN_thTra4Y_dChzy2DF3ephWvj6Z0vSTkauaNov0_W7vrz_JZx-vR9Kiha7eJtpDFw0ZipivvUM_iPhkFnn_O8dohQay_4sQEGjwP4qI68TOLKfhqQPRFCkjKkWV7TFnJ0WFaajoJa_7jAswe1AUKPri5vEkjlB7eV0VxaB7otCUyTFzYfQWqAWGn3SZ7KtgS5SSbBb0UCkX-SvBe1Qvx6TBpJb0NAsZDX3wmjta8-vP1X4DWJsSHwoaiPz3DnctxRPPRU585pSFmlmsmPblK8_JGR-PxDB5-ahB5PgHbvyW7UQFPdq4P_YzXrzATkLlzxnoM63WZ_6NgS_8JUHuU3ab9QFY0tIXFdM8eAhFLNuV8-ukQpg1znoZFqYI1kpEi_g:",
}

HEADERS = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "accept-language": "en-GB,en-US;q=0.9,en;q=0.8,fr;q=0.7",
    "cache-control": "max-age=0",
    "priority": "u=0, i",
    "referer": "https://usa.pelotan.cc/collections/recovery",
    "sec-ch-ua": '"Google Chrome";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "document",
    "sec-fetch-mode": "navigate",
    "sec-fetch-site": "same-origin",
    "sec-fetch-user": "?1",
    "upgrade-insecure-requests": "1",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
}


def get_categories():
    try:
        response = None
        for i in range(3):
            try:
                response = requests.get(
                    f"{BASE_URL}/pages/subscription", cookies=COOKIES, headers=HEADERS
                )
                if response.status_code == 200 and response.text:
                    break
            except requests.exceptions.RequestException as e:
                logging.error(f"Request attempt {i+1} failed: {e}")
                continue

        if response is None or response.status_code != 200:
            logging.error("Failed to fetch main page after 3 attempts")
            return []

        soup = BeautifulSoup(response.text, "html.parser")

        categories = []
        for link in soup.select("a.navlink.navlink--grandchild"):
            name = link.select_one("span.navtext").get_text(strip=True)
            url = BASE_URL + link["href"]
            categories.append({"name": name, "url": url})
            logging.info(f"Found category: {name} -> {url}")

        logging.info(f"Total categories found: {len(categories)}")

        with open("usa_peloton_categories.json", "w", encoding="utf-8") as f:
            json.dump(categories, f, indent=4, ensure_ascii=False)
        logging.info("Categories saved to categories.json")

        return categories

    except Exception as e:
        logging.error(f"Error in get_categories: {e}")
        return []


def get_products(categories):
    products_data = {}

    for cat in categories:
        cat_name = cat["name"]
        cat_url = cat["url"]
        logging.info(f"Scraping products from category: {cat_name} -> {cat_url}")

        response = None
        for i in range(3):
            try:
                response = requests.get(cat_url, cookies=COOKIES, headers=HEADERS)
                if response.status_code == 200 and response.text:
                    break
            except requests.exceptions.RequestException as e:
                logging.error(f"Request attempt {i+1} for '{cat_name}' failed: {e}")
                continue

        if response is None or response.status_code != 200:
            logging.error(f"Failed to fetch category: {cat_name} after 3 attempts")
            continue

        try:
            soup = BeautifulSoup(response.text, "html.parser")
            product_urls = set()
            for link in soup.select("a.product-link"):
                href = link.get("href")
                if href and "/products/" in href:
                    full_url = BASE_URL + href
                    product_urls.add(full_url)

            products_data[cat_name] = list(product_urls)
            logging.info(f"Found {len(product_urls)} unique products in '{cat_name}'")
            print(f"[{cat_name}] -> {len(product_urls)} unique products")
        except Exception as e:
            logging.error(f"Error parsing products for '{cat_name}': {e}")
            continue

    try:
        with open("usa_peloton_products_links.json", "w", encoding="utf-8") as f:
            json.dump(products_data, f, indent=4, ensure_ascii=False)
        logging.info("Products saved to usa_peloton_products_links.json")
    except IOError as e:
        logging.error(f"Error saving usa_peloton_products_links.json: {e}")

    return products_data


def get_product_details(products_data):
    all_details = []
    seen_urls = set()

    for cat_name, product_urls in products_data.items():
        logging.info(f"Scraping details for category: {cat_name}")

        for product_url in product_urls:
            if product_url in seen_urls:
                logging.info(f"Skipping duplicate: {product_url}")
                continue
            seen_urls.add(product_url)
            logging.info(f"Scraping product: {product_url}")

            response = None
            for i in range(3):
                try:
                    response = requests.get(product_url, cookies=COOKIES, headers=HEADERS)
                    if response.status_code == 200 and response.text:
                        break
                except requests.exceptions.RequestException as e:
                    logging.error(f"Request attempt {i+1} for '{product_url}' failed: {e}")
                    continue

            if response is None or response.status_code != 200:
                logging.error(f"Failed to fetch product: {product_url} after 3 attempts")
                continue

            try:
                soup = BeautifulSoup(response.text, "html.parser")
                product_detail = {}

                # Extract product JSON from data-product-json script tag
                product_json_tag = soup.find("script", attrs={"type": "application/json", "data-product-json": True})
                if product_json_tag:
                    product_json = json.loads(product_json_tag.string)
                    product_detail["id"] = product_json.get("id")
                    product_detail["title"] = product_json.get("title")
                    product_detail["handle"] = product_json.get("handle")
                    product_detail["vendor"] = product_json.get("vendor")
                    product_detail["type"] = product_json.get("type")
                    product_detail["tags"] = product_json.get("tags", [])
                    product_detail["price"] = product_json.get("price")
                    product_detail["price_min"] = product_json.get("price_min")
                    product_detail["price_max"] = product_json.get("price_max")
                    product_detail["available"] = product_json.get("available")
                    product_detail["compare_at_price"] = product_json.get("compare_at_price")
                    product_detail["description"] = product_json.get("description")
                    product_detail["options"] = product_json.get("options", [])
                    product_detail["images"] = product_json.get("images", [])
                    product_detail["variants"] = product_json.get("variants", [])
                    product_detail["published_at"] = product_json.get("published_at")
                    product_detail["requires_selling_plan"] = product_json.get("requires_selling_plan")
                    product_detail["selling_plan_groups"] = product_json.get("selling_plan_groups", [])

                # Extract rating from ld+json
                for ld_tag in soup.find_all("script", type="application/ld+json"):
                    try:
                        ld_data = json.loads(ld_tag.string)
                        if ld_data.get("@type") == "Product":
                            rating = ld_data.get("aggregateRating")
                            if rating:
                                product_detail["rating"] = rating.get("ratingValue")
                                product_detail["review_count"] = rating.get("reviewCount")
                            offers = ld_data.get("offers", [])
                            if offers:
                                product_detail["offers"] = offers
                            break
                    except (json.JSONDecodeError, AttributeError):
                        continue

                product_detail["product_url"] = product_url
                product_detail["category_name"] = cat_name
                all_details.append(product_detail)
                logging.info(f"Scraped details for: {product_detail.get('title', product_url)}")
                print(f"  Scraped: {product_detail.get('title', product_url)}")
                try:
                    with open("usa_peloton_product_details.json", "w", encoding="utf-8") as f:
                        json.dump(all_details, f, indent=4, ensure_ascii=False)
                    logging.info("Product details saved to usa_peloton_product_details.json")
                except IOError as e:
                    logging.error(f"Error saving usa_peloton_product_details.json: {e}")

            except Exception as e:
                logging.error(f"Error parsing product details for '{product_url}': {e}")
                continue


    return all_details


# ---------------------------------------------------------------------------
# Shopify product-import CSV export (inline, no external module)
# ---------------------------------------------------------------------------

SHOPIFY_CSV_HEADERS = [
    "Handle", "Title", "Body (HTML)", "Vendor", "Product Category", "Type",
    "Tags", "Published", "Option1 Name", "Option1 Value", "Option2 Name",
    "Option2 Value", "Option3 Name", "Option3 Value", "Variant SKU",
    "Variant Grams", "Variant Inventory Tracker", "Variant Inventory Qty",
    "Variant Inventory Policy", "Variant Fulfillment Service", "Variant Price",
    "Variant Requires Shipping", "Variant Taxable", "Variant Barcode",
    "Image Src", "Image Position", "Image Alt Text", "Gift Card",
    "SEO Title", "SEO Description",
    "Google Shopping / Google Product Category", "Google Shopping / Gender",
    "Google Shopping / Age Group", "Google Shopping / MPN",
    "Google Shopping / Condition", "Google Shopping / Custom Product",
    "Variant Image", "Variant Weight Unit", "Variant Tax Code",
    "Cost per item", "Included / United States", "Price / United States",
    "Compare At Price / United States", "Included / International",
    "Price / International", "Compare At Price / International", "Status",
]

SHOPIFY_DEFAULTS = {
    "product_category": "Health & Beauty > Personal Care",
    "google_product_category": "Health & Beauty > Personal Care > Sunscreen",
    "google_age_group": "adult",
    "google_condition": "new",
    "google_custom_product": "FALSE",
    "google_gender": "unisex",
    "weight_unit": "g",
    "price_divisor": 100,
    "inventory_policy": "deny",
    "fulfillment_service": "manual",
    "status": "active",
    "published": "TRUE",
    "gift_card": "FALSE",
}


def _shopify_bool(v):
    if v is None:
        return ""
    return "TRUE" if bool(v) else "FALSE"


def _shopify_money(v):
    if v is None or v == "":
        return ""
    try:
        return f"{float(v):.2f}"
    except (TypeError, ValueError):
        return ""


def _shopify_slugify(text):
    text = (text or "").lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return re.sub(r"-+", "-", text).strip("-")[:200]


def _shopify_empty_row():
    return {h: "" for h in SHOPIFY_CSV_HEADERS}


def _shopify_clean_body_html(html):
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all(True):
        for attr in list(tag.attrs.keys()):
            if attr.startswith("data-"):
                del tag[attr]
        if "class" in tag.attrs:
            kept = [c for c in tag["class"]
                    if not c.startswith("ace-line") and not c.startswith("old-record-id-")
                    and "notion" not in c.lower() and "lark" not in c.lower()]
            if kept:
                tag["class"] = kept
            else:
                del tag["class"]
    return str(soup).strip()


def _shopify_strip_html(html):
    if not html:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def _price_to_cents(value):
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return int(round(value))
    s = str(value).replace("$", "").replace(",", "").strip()
    try:
        return int(round(float(s) * 100))
    except ValueError:
        return None


def _build_description_html(detail):
    parts = []
    short_desc = detail.get("short_description")
    if short_desc:
        parts.append(f"<p>{short_desc}</p>")
    desc = detail.get("description")
    if desc:
        parts.append(str(desc))
    features = detail.get("features") or []
    if features:
        items = "".join(f"<li>{f}</li>" for f in features if f)
        parts.append(f"<ul>{items}</ul>")
    specs = detail.get("specifications") or {}
    if isinstance(specs, dict) and specs:
        rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in specs.items())
        parts.append(f"<table>{rows}</table>")
    return "\n".join(parts)


def _shopify_product_from_detail(detail):
    """Convert one scraped product detail dict into the Shopify exporter schema."""
    title = detail.get("title") or ""
    handle = detail.get("handle")
    if not handle:
        canonical = detail.get("canonical_url") or detail.get("product_url") or ""
        if "/products/" in canonical:
            handle = canonical.rsplit("/products/", 1)[-1].split("?")[0].strip("/")
    if not handle:
        handle = _shopify_slugify(title)

    vendor = detail.get("brand") or detail.get("vendor") or "Pelotan"

    breadcrumbs = detail.get("breadcrumbs") or []
    category = ""
    if breadcrumbs:
        last = breadcrumbs[-1]
        category = last.get("name") if isinstance(last, dict) else str(last)
    if not category:
        category = detail.get("category_name") or detail.get("type") or ""

    tags = []
    for b in breadcrumbs:
        name = b.get("name") if isinstance(b, dict) else str(b)
        if name:
            tags.append(name)
    sub = detail.get("listing_subcategory")
    if sub:
        tags.append(sub)
    for t in (detail.get("tags") or []):
        tags.append(t)
    if detail.get("category_name") and detail["category_name"] not in tags:
        tags.append(detail["category_name"])

    images = []
    for img in (detail.get("images") or []):
        if isinstance(img, dict):
            url = img.get("src") or img.get("url")
        else:
            url = img
        if not url:
            continue
        if url.startswith("//"):
            url = "https:" + url
        if url not in images:
            images.append(url)
    featured = detail.get("featured_image")
    if isinstance(featured, dict):
        featured = featured.get("src") or featured.get("url")
    if featured:
        if featured.startswith("//"):
            featured = "https:" + featured
        if featured not in images:
            images.insert(0, featured)

    description_html = detail.get("description") or _build_description_html(detail)

    options_in = detail.get("options") or []
    options = []
    for opt in options_in:
        if isinstance(opt, dict):
            options.append({"name": opt.get("name", ""), "values": opt.get("values", [])})
        elif isinstance(opt, str):
            options.append({"name": opt, "values": []})

    variants_in = detail.get("variants") or []
    variants = []
    offers = detail.get("offers") or []

    def _offer_price_cents(offer):
        if not isinstance(offer, dict):
            return None
        return _price_to_cents(offer.get("price"))

    if variants_in:
        for v in variants_in:
            fi = v.get("featured_image")
            if isinstance(fi, dict):
                fi = fi.get("src") or fi.get("url") or ""
            fi = fi or ""
            if fi.startswith("//"):
                fi = "https:" + fi
            variants.append({
                "sku": v.get("sku") or "",
                "price": v.get("price"),
                "compare_at_price": v.get("compare_at_price"),
                "option1": v.get("option1"),
                "option2": v.get("option2"),
                "option3": v.get("option3"),
                "weight": v.get("grams") or v.get("weight") or 0,
                "barcode": v.get("barcode") or "",
                "inventory_quantity": v.get("inventory_quantity", 0),
                "inventory_management": v.get("inventory_management") or "shopify",
                "requires_shipping": v.get("requires_shipping", True),
                "taxable": v.get("taxable", True),
                "featured_image": fi,
            })
    elif offers:
        for i, offer in enumerate(offers):
            variants.append({
                "sku": offer.get("sku", "") if isinstance(offer, dict) else "",
                "price": _offer_price_cents(offer),
                "compare_at_price": None,
                "option1": (offer.get("name") if isinstance(offer, dict) else None) or ("Default Title" if i == 0 else f"Variant {i+1}"),
                "option2": None,
                "option3": None,
                "weight": 0,
                "barcode": "",
                "inventory_quantity": 0,
                "inventory_management": "shopify",
                "requires_shipping": True,
                "taxable": True,
                "featured_image": "",
            })
    else:
        variants.append({
            "sku": detail.get("sku") or "",
            "price": detail.get("price"),
            "compare_at_price": detail.get("compare_at_price"),
            "option1": "Default Title",
            "option2": None,
            "option3": None,
            "weight": 0,
            "barcode": "",
            "inventory_quantity": 0,
            "inventory_management": "shopify",
            "requires_shipping": True,
            "taxable": True,
            "featured_image": "",
        })
        if not options:
            options = [{"name": "Title", "values": ["Default Title"]}]

    return {
        "handle": handle,
        "title": title,
        "vendor": vendor,
        "category": category,
        "product_type": detail.get("type") or category,
        "description_html": description_html,
        "description_text": _shopify_strip_html(description_html),
        "meta_description": detail.get("meta_description") or "",
        "tags": tags,
        "options": options,
        "images": images,
        "featured_image": images[0] if images else "",
        "og_image_alt": title,
        "variants": variants,
        "published": detail.get("published_at") is not None,
    }


def build_shopify_products(details):
    """Walk the scraped details list, expand series, dedup by handle."""
    seen = set()
    out = []
    for d in details or []:
        if not isinstance(d, dict) or d.get("error"):
            continue
        dtype = d.get("type")
        if dtype == "series":
            for model in (d.get("models") or []):
                sub = model.get("detail") if isinstance(model, dict) else None
                if not sub:
                    continue
                mapped = _shopify_product_from_detail(sub)
                if not mapped["handle"] or mapped["handle"] in seen:
                    continue
                seen.add(mapped["handle"])
                out.append(mapped)
        elif dtype == "skipped":
            continue
        else:
            mapped = _shopify_product_from_detail(d)
            if not mapped["handle"] or mapped["handle"] in seen:
                continue
            seen.add(mapped["handle"])
            out.append(mapped)
    return out


def flatten_variants(products):
    """Explode every product into one row per variant. variant=None when empty."""
    out = []
    for product in products:
        if product.get("error"):
            continue
        product_fields = {k: v for k, v in product.items() if k != "variants"}
        variants = product.get("variants") or []
        if not variants:
            out.append({**product_fields, "variant": None})
            continue
        for v in variants:
            out.append({**product_fields, "variant": v})
    return out


def _build_product_rows(product, cfg, emit_gallery_rows=True):
    rows = []
    handle = product.get("handle") or product.get("slug") or _shopify_slugify(product.get("title", ""))
    title = (product.get("title") or "").strip()
    vendor = (product.get("vendor") or "").strip()
    category = (product.get("category") or "").strip()
    product_type = (product.get("product_type") or category or "").strip()

    body_html = _shopify_clean_body_html(product.get("description_html") or "")
    seo_source = product.get("meta_description") or product.get("description_text") or _shopify_strip_html(body_html)
    seo_desc = _shopify_strip_html(seo_source)[:320]

    tags_list = product.get("tags") or []
    seen_tags = set()
    tags_clean = []
    for t in tags_list:
        t = (t or "").strip()
        k = t.lower()
        if t and k not in seen_tags:
            seen_tags.add(k)
            tags_clean.append(t)
    tags_str = ", ".join(tags_clean)

    options = product.get("options") or []
    option_names = [o.get("name", "") for o in options]
    while len(option_names) < 3:
        option_names.append("")

    images = product.get("images") or []
    featured_image = product.get("featured_image") or (images[0] if images else "")
    if featured_image and featured_image.startswith("//"):
        featured_image = "https:" + featured_image
    image_alt = product.get("og_image_alt") or title

    variants = product.get("variants") or []
    if not variants:
        variants = [{"sku": "", "price": None, "compare_at_price": None,
                     "option1": "", "option2": "", "option3": ""}]

    divisor = cfg.get("price_divisor") or 1
    for idx, v in enumerate(variants):
        row = _shopify_empty_row()
        row["Handle"] = handle
        if idx == 0:
            row["Title"] = title
            row["Body (HTML)"] = body_html
            row["Vendor"] = vendor
            row["Product Category"] = cfg["product_category"]
            row["Type"] = product_type
            row["Tags"] = tags_str
            row["Published"] = cfg["published"]
            row["SEO Title"] = title[:70]
            row["SEO Description"] = seo_desc
            row["Gift Card"] = cfg["gift_card"]
            row["Status"] = cfg["status"]
            row["Image Src"] = featured_image
            row["Image Position"] = "1" if featured_image else ""
            row["Image Alt Text"] = image_alt
            row["Google Shopping / Google Product Category"] = cfg["google_product_category"]
            row["Google Shopping / Gender"] = cfg["google_gender"]
            row["Google Shopping / Age Group"] = cfg["google_age_group"]
            row["Google Shopping / Condition"] = cfg["google_condition"]
            row["Google Shopping / Custom Product"] = cfg["google_custom_product"]

        row["Option1 Name"] = option_names[0]
        row["Option1 Value"] = v.get("option1") or ""
        row["Option2 Name"] = option_names[1]
        row["Option2 Value"] = v.get("option2") or ""
        row["Option3 Name"] = option_names[2]
        row["Option3 Value"] = v.get("option3") or ""

        row["Variant SKU"] = v.get("sku") or ""
        weight = v.get("weight")
        row["Variant Grams"] = str(int(weight)) if isinstance(weight, (int, float)) else "0"
        row["Variant Inventory Tracker"] = v.get("inventory_management") or "shopify"
        qty = v.get("inventory_quantity")
        row["Variant Inventory Qty"] = str(int(qty)) if isinstance(qty, (int, float)) else "0"
        row["Variant Inventory Policy"] = cfg["inventory_policy"]
        row["Variant Fulfillment Service"] = cfg["fulfillment_service"]

        price_raw = v.get("price")
        compare_raw = v.get("compare_at_price")
        price = (price_raw / divisor) if isinstance(price_raw, (int, float)) else None
        compare = (compare_raw / divisor) if isinstance(compare_raw, (int, float)) else None

        row["Variant Price"] = _shopify_money(price)
        row["Variant Requires Shipping"] = _shopify_bool(v.get("requires_shipping", True))
        row["Variant Taxable"] = _shopify_bool(v.get("taxable", True))
        row["Variant Barcode"] = v.get("barcode") or ""
        row["Variant Image"] = v.get("featured_image") or ""
        row["Variant Weight Unit"] = cfg["weight_unit"]
        row["Included / United States"] = "TRUE"
        row["Price / United States"] = _shopify_money(price)
        row["Compare At Price / United States"] = _shopify_money(compare)
        row["Included / International"] = "TRUE"
        row["Price / International"] = _shopify_money(price)
        row["Compare At Price / International"] = _shopify_money(compare)
        rows.append(row)

    if emit_gallery_rows:
        used = {featured_image} if featured_image else set()
        position = 2 if featured_image else 1
        for img in images:
            if not img:
                continue
            normalized = "https:" + img if img.startswith("//") else img
            if normalized in used:
                continue
            row = _shopify_empty_row()
            row["Handle"] = handle
            row["Image Src"] = normalized
            row["Image Position"] = str(position)
            row["Image Alt Text"] = image_alt
            rows.append(row)
            used.add(normalized)
            position += 1
    return rows


def convert_to_shopify_csv(products, output_path, defaults=None):
    """Write a Shopify product-import CSV. Auto-detects by-variant shape."""
    cfg = {**SHOPIFY_DEFAULTS, **(defaults or {})}
    products = list(products)
    by_variant_mode = any("variant" in p and "variants" not in p for p in products)

    all_rows = []
    for product in products:
        if product.get("error"):
            continue
        if "variant" in product and "variants" not in product:
            v = product.get("variant")
            product = {**{k: val for k, val in product.items() if k != "variant"},
                       "variants": [v] if v else []}
        all_rows.extend(_build_product_rows(product, cfg, emit_gallery_rows=not by_variant_mode))

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SHOPIFY_CSV_HEADERS,
                                delimiter=",", quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(all_rows)
    return len(all_rows)


SCHEDULER_FILE = "scheduler.json"
INTERVAL_SECONDS = 7 * 24 * 60 * 60  # 1 week


def load_scheduler():
    if os.path.exists(SCHEDULER_FILE):
        with open(SCHEDULER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_scheduler(data):
    with open(SCHEDULER_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def is_time_to_run(scheduler):
    last_run = scheduler.get("last_run")
    if not last_run:
        return True
    last_run_time = datetime.strptime(last_run, "%Y-%m-%d %H:%M:%S")
    next_run_time = last_run_time + timedelta(seconds=INTERVAL_SECONDS)
    return datetime.now() >= next_run_time


def run_scraper():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"\n{'='*50}")
    print(f"Scraper run started at: {timestamp}")
    print(f"{'='*50}")

    categories = get_categories()
    if not categories:
        print("No categories found. Skipping this run.")
        return

    for cat in categories:
        print(f"{cat['name']} : {cat['url']}")

    print("\nScraping products from each category...")
    products = get_products(categories)
    print(f"\nTotal categories scraped: {len(products)}")
    for cat_name, urls in products.items():
        print(f"  {cat_name}: {len(urls)} products")

    print("\nScraping product details...")
    details = get_product_details(products)
    print(f"\nTotal unique product details scraped: {len(details)}")

    shopify_products = build_shopify_products(details)
    by_variant = flatten_variants(shopify_products)
    csv_path = f"usa_pelotan_shopify_{timestamp}.csv"
    try:
        written = convert_to_shopify_csv(by_variant, csv_path)
        logging.info(f"Shopify CSV written: {csv_path} ({written} rows)")
        print(f"\nShopify CSV saved: {csv_path} ({written} rows)")
    except Exception as e:
        logging.error(f"Error writing Shopify CSV: {e}")

    scheduler = load_scheduler()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    next_run = (datetime.now() + timedelta(seconds=INTERVAL_SECONDS)).strftime("%Y-%m-%d %H:%M:%S")
    scheduler["last_run"] = now_str
    scheduler["next_run"] = next_run
    scheduler["run_count"] = scheduler.get("run_count", 0) + 1
    save_scheduler(scheduler)
    print(f"\nScheduler updated: next run at {next_run}")


if __name__ == "__main__":
    print("Pelotan Scraper - Automated Weekly Mode")
    print("Press Ctrl+C to stop\n")

    while True:
        scheduler = load_scheduler()

        if is_time_to_run(scheduler):
            run_scraper()
        else:
            last_run = scheduler.get("last_run", "N/A")
            next_run = scheduler.get("next_run", "N/A")
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Not time yet. Last run: {last_run} | Next run: {next_run}")

        # Check every 1 hour if it's time to run
        time.sleep(3600)
