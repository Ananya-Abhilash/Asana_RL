"""Simple Y Combinator companies scraper and cache.

Saves JSON to `output/sources/ycombinator.json` by default. Respects cache unless --force.
"""
import os
import json
import time
import requests
from bs4 import BeautifulSoup


from src.config import (
    YC_SCRAPER_ENABLED,
    YC_OUTPUT_PATH,
    FAIL_ON_SCRAPING_ERROR,
    USER_PROVIDED_COMPANIES_FILE
)

def fetch_yc_companies(output_path=YC_OUTPUT_PATH, pages=5, force=False, sleep=1.0):
    # 1. Try to load from User Provided File if configured
    if USER_PROVIDED_COMPANIES_FILE and os.path.exists(USER_PROVIDED_COMPANIES_FILE):
        print(f"Loading companies from user provided file: {USER_PROVIDED_COMPANIES_FILE}")
        with open(USER_PROVIDED_COMPANIES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)

    # 2. Check cache if not forced
    if os.path.exists(output_path) and not force:
        with open(output_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f'Using cached YC companies ({len(data)} entries) at {output_path}')
        return data

    if not YC_SCRAPER_ENABLED:
        print("YC Scraper is disabled in config. Returning default/empty list.")
        # Minimal fallback so the app runs out of the box without internet/scraper
        return [{'name': 'Acme Corp', 'url': 'https://example.com'}]

    # 3. Scrape
    companies = []
    base = 'https://www.ycombinator.com/companies'
    session = requests.Session()
    headers = {'User-Agent': 'Asana-RL-DataGenerator/1.0 (+https://example.com)'}

    try:
        for p in range(1, pages + 1):
            url = base if p == 1 else f'{base}?page={p}'
            print('Fetching', url)
            resp = session.get(url, headers=headers, timeout=30)
            if resp.status_code != 200:
                print('Warning: non-200 response', resp.status_code)
                if FAIL_ON_SCRAPING_ERROR:
                    raise Exception(f"Failed to fetch {url}: {resp.status_code}")
                break
            soup = BeautifulSoup(resp.text, 'lxml')

            # heuristic: companies often listed as links with company names; collect common patterns
            seen = set()
            for tag in soup.select('a'):
                text = tag.get_text(strip=True)
                href = tag.get('href')
                if not text:
                    continue
                # simple heuristic: company names are short (<=5 words) and start with uppercase
                if 0 < len(text.split()) <= 5 and text[0].isupper():
                    name = text
                    domain = None
                    # try to extract domain from link if it points to company site
                    if href and href.startswith('http') and 'ycombinator.com' not in href:
                        domain = href
                    key = (name, domain)
                    if key in seen:
                        continue
                    seen.add(key)
                    # Exclude obviously wrong ones (heuristic refinement)
                    if name in ['Jobs', 'Companies', 'Lists', 'Startup Jobs', 'Apply', 'Legal']:
                        continue

                    companies.append({'name': name, 'url': domain})
            time.sleep(sleep)

        # dedupe by name
        uniq = {}
        for c in companies:
            name = c['name']
            if name not in uniq:
                uniq[name] = c

        out = list(uniq.values())
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
        print(f'Wrote {len(out)} companies to {output_path}')
        return out

    except Exception as e:
        print(f"Error during scraping: {e}")
        if FAIL_ON_SCRAPING_ERROR:
            raise e
        return [{'name': 'Fallback Corp', 'url': 'https://fallback.com'}]


if __name__ == '__main__':
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument('--pages', type=int, default=5)
    p.add_argument('--out', default='output/sources/ycombinator.json')
    p.add_argument('--force', action='store_true')
    args = p.parse_args()
    fetch_yc_companies(output_path=args.out, pages=args.pages, force=args.force)
