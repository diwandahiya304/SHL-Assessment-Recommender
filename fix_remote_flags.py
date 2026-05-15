"""
Fix the remote_testing and adaptive_irt flags in the catalog by properly parsing
the catalogue__circle -yes span from the catalog pages.
"""

import requests
import json
import time
from bs4 import BeautifulSoup

BASE_URL = "https://www.shl.com"
CATALOG_URL = "https://www.shl.com/solutions/products/product-catalog/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}

def fetch_page(start_offset: int, session) -> str:
    r = session.get(CATALOG_URL, headers=HEADERS, params={"start": start_offset}, timeout=30)
    r.raise_for_status()
    return r.text

def parse_individual_tests(html: str) -> list[dict]:
    """Parse Individual Test Solutions table."""
    soup = BeautifulSoup(html, "lxml")
    
    individual_table = None
    for table in soup.find_all("table"):
        th = table.find("th")
        if th and "Individual Test Solutions" in th.get_text():
            individual_table = table
            break
    
    if not individual_table:
        return []
    
    results = []
    for row in individual_table.find_all("tr"):
        if row.find("th"):
            continue
        cells = row.find_all("td")
        if len(cells) < 4:
            continue
        
        # Name + URL
        link = cells[0].find("a")
        if not link:
            continue
        name = link.get_text(strip=True)
        href = link.get("href", "")
        url = BASE_URL + href if not href.startswith("http") else href
        
        # Remote testing: span with class -yes
        remote = bool(cells[1].find("span", class_="-yes"))
        
        # Adaptive/IRT
        adaptive = bool(cells[2].find("span", class_="-yes"))
        
        # Test type codes
        type_text = cells[3].get_text(strip=True)
        
        results.append({
            "name": name,
            "url": url,
            "test_type": type_text,
            "remote_testing": remote,
            "adaptive_irt": adaptive,
        })
    
    return results

# Scrape all pages
session = requests.Session()
all_assessments = []
seen_urls = set()

offset = 0
page = 1
while True:
    print(f"Page {page} (offset {offset})...")
    html = fetch_page(offset, session)
    items = parse_individual_tests(html)
    
    if not items:
        print("  No items found, stopping")
        break
    
    new = 0
    for item in items:
        if item["url"] not in seen_urls:
            seen_urls.add(item["url"])
            all_assessments.append(item)
            new += 1
    
    print(f"  Found {len(items)}, new {new} (total {len(all_assessments)})")
    
    if new == 0:
        break
    
    offset += 12
    page += 1
    time.sleep(0.5)

print(f"\nTotal: {len(all_assessments)}")

# Count remote/adaptive
remote_count = sum(1 for a in all_assessments if a["remote_testing"])
adaptive_count = sum(1 for a in all_assessments if a["adaptive_irt"])
print(f"Remote testing: {remote_count}/{len(all_assessments)}")
print(f"Adaptive/IRT: {adaptive_count}/{len(all_assessments)}")

# Now merge with existing catalog to add descriptions
with open("shl_catalog.json", "r", encoding="utf-8") as f:
    existing = json.load(f)

existing_by_url = {a["url"]: a for a in existing}
existing_by_name = {a["name"]: a for a in existing}

TEST_TYPE_MAP = {
    "A": "Ability & Aptitude",
    "B": "Biodata & Situational Judgement",
    "C": "Competencies",
    "D": "Development & 360",
    "E": "Assessment Exercises",
    "K": "Knowledge & Skills",
    "P": "Personality & Behavior",
    "S": "Simulations",
}

merged = []
for item in all_assessments:
    # Get existing entry for description
    existing_entry = existing_by_url.get(item["url"]) or existing_by_name.get(item["name"]) or {}
    
    # Parse type codes
    type_codes = [c for c in item["test_type"] if c in TEST_TYPE_MAP]
    type_names = [TEST_TYPE_MAP[c] for c in type_codes]
    
    merged.append({
        "name": item["name"],
        "url": item["url"],
        "test_type": ", ".join(type_codes),
        "test_type_names": ", ".join(type_names),
        "remote_testing": item["remote_testing"],
        "adaptive_irt": item["adaptive_irt"],
        "description": existing_entry.get("description", ""),
        "job_levels": existing_entry.get("job_levels", ["All Levels"]),
    })

print(f"Merged: {len(merged)} assessments")

with open("shl_catalog.json", "w", encoding="utf-8") as f:
    json.dump(merged, f, indent=2, ensure_ascii=False)

print("Saved to shl_catalog.json")
print("\nSample:")
for a in merged[:5]:
    print(f"  {a['name']}: remote={a['remote_testing']}, adaptive={a['adaptive_irt']}, type={a['test_type']}")
