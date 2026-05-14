# USA Pelotan Scraper

Scraper for the Shopify storefront at [usa.pelotan.cc](https://usa.pelotan.cc/). Walks the site in three steps — categories → product links → full product details — then exports both a raw JSON dataset and a Shopify-ready variant-wise CSV.

A built-in scheduler can run the pipeline on a weekly cadence.

## Output

| File | Contents |
|---|---|
| `usa_peloton_product_details.json` | Full scraped dataset — one entry per product with title, vendor, description, images, options, and per-variant price/SKU/inventory. |
| `usa_pelotan_shopify_<timestamp>.csv` | Shopify product CSV — one row per variant, ready for [Shopify Bulk Import](https://help.shopify.com/en/manual/products/import-export). Generated automatically on each run. |
| `usa_pelotan_shopify_sample.csv` | Sample Shopify CSV from a past run, included as a reference. |

## Install

```bash
python -m venv venv
venv\Scripts\activate         # Windows
# source venv/bin/activate    # macOS / Linux
pip install -r requirements.txt
```

## Run

```bash
python usa.pelotan.py
```

This starts the **scheduler loop**:

- On first run (no `scheduler.json`), creates the file and runs the pipeline immediately.
- On subsequent invocations, reads `next_run` and either runs now (if due) or sleeps until the next check.
- Default cadence: **every 7 days**.

Stop with `Ctrl+C`.

### One-off run without the scheduler

Replace the `if __name__ == "__main__":` block at the bottom of `usa.pelotan.py` to call `run_scraper()` directly.

## Pipeline

1. **`get_categories()`** — fetches `/pages/subscription` and parses the in-page category links. Saved to `usa_peloton_categories.json`.
2. **`get_products(categories)`** — for each category page, collects product links from the product grid. Saved to `usa_peloton_products_links.json`.
3. **`get_product_details(products)`** — for each product page, parses Shopify product JSON-LD and the page HTML to extract title, vendor, description, images, options, and per-variant price/SKU/inventory. Saved to `usa_peloton_product_details.json`.
4. **`build_shopify_products(details)` → `convert_to_shopify_csv(...)`** — flattens to Shopify variant-wise rows and writes a timestamped CSV.

## Logging

- File: `usa.peloton.log` (mode `w`, level `DEBUG`, overwritten each run).
- Console: brief progress output.

## Notes

- This site is Shopify-backed — most product data is already structured in the page's Shopify object. The scraper parses HTML primarily for category structure and falls back to standard Shopify variant fields elsewhere.
- The cookie blob at the top of `usa.pelotan.py` was captured from a real browser session. It is not required for scraping but matches what the live site sends; refresh `_shopify_essential` and `_shopify_s` if you hit a Shopify bot challenge.
- Intermediates (`usa_peloton_categories.json`, `usa_peloton_products_links.json`), the log, and the scheduler state are git-ignored — they regenerate on every run.
