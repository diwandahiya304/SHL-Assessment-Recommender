"""
SHL Product Catalog Scraper - Properly extracts Individual Test Solutions only.
"""

import requests
from bs4 import BeautifulSoup
import json
import time

BASE_URL = "https://www.shl.com"
CATALOG_URL = "https://www.shl.com/solutions/products/product-catalog/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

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


def fetch_page(start_offset: int, session: requests.Session) -> str | None:
    """Fetch a catalog page at a given start offset."""
    params = {"start": start_offset, "type": 1}  # type=1 means Individual Test Solutions
    try:
        r = session.get(CATALOG_URL, headers=HEADERS, params=params, timeout=30)
        r.raise_for_status()
        return r.text
    except Exception as e:
        print(f"Error fetching offset {start_offset}: {e}")
        return None


def parse_individual_tests(html: str) -> list[dict]:
    """Parse Individual Test Solutions table from page HTML."""
    soup = BeautifulSoup(html, "lxml")
    
    assessments = []
    
    # Find the Individual Test Solutions table specifically
    individual_table = None
    for table in soup.find_all("table"):
        th = table.find("th")
        if th and "Individual Test Solutions" in th.get_text():
            individual_table = table
            break
    
    if not individual_table:
        # Try with type=1 filter - may show only individual tests
        for table in soup.find_all("table"):
            th = table.find("th")
            if th:
                print(f"  Table heading: {th.get_text(strip=True)}")
        return assessments
    
    rows = individual_table.find_all("tr")
    
    for row in rows:
        # Skip header rows
        if row.find("th"):
            continue
        
        cells = row.find_all("td")
        if len(cells) < 2:
            continue
        
        # Cell 0: Name + Link
        name_cell = cells[0]
        link = name_cell.find("a")
        if not link:
            continue
        
        name = link.get_text(strip=True)
        href = link.get("href", "")
        
        if not name or not href:
            continue
        
        url = BASE_URL + href if not href.startswith("http") else href
        
        # Cell 1: Remote Testing (check for checkmark)
        remote_testing = False
        if len(cells) > 1:
            remote_cell = cells[1]
            # Check for tick/check mark icon
            if remote_cell.find(class_=lambda c: c and any(x in str(c).lower() for x in ["tick", "check", "yes"])):
                remote_testing = True
            # Alternatively check img alt text
            img = remote_cell.find("img")
            if img and img.get("alt", "").lower() in ["yes", "true", "tick", "check"]:
                remote_testing = True
            # Or if there's any non-empty content (sometimes a checkmark character)
            remote_text = remote_cell.get_text(strip=True)
            if remote_text and remote_text not in ["", " ", "-"]:
                remote_testing = True
        
        # Cell 2: Adaptive/IRT
        adaptive_irt = False
        if len(cells) > 2:
            adaptive_cell = cells[2]
            adaptive_text = adaptive_cell.get_text(strip=True)
            if adaptive_text and adaptive_text not in ["", " ", "-"]:
                adaptive_irt = True
        
        # Cell 3: Test Type codes
        test_type_codes = []
        test_type_names = []
        if len(cells) > 3:
            type_cell = cells[3]
            type_text = type_cell.get_text(strip=True)
            for code in type_text:
                if code in TEST_TYPE_MAP:
                    test_type_codes.append(code)
                    test_type_names.append(TEST_TYPE_MAP[code])
        
        assessment = {
            "name": name,
            "url": url,
            "test_type": ", ".join(test_type_codes),
            "test_type_names": ", ".join(test_type_names),
            "remote_testing": remote_testing,
            "adaptive_irt": adaptive_irt,
        }
        assessments.append(assessment)
    
    return assessments


def get_total_count(html: str) -> int:
    """Extract total count of Individual Test Solutions."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    
    # Look for result count text
    import re
    text = soup.get_text()
    
    # Pattern: "Showing X-Y of Z results"
    match = re.search(r"(\d+)\s*[-–]\s*(\d+)\s+of\s+(\d+)", text)
    if match:
        return int(match.group(3))
    
    # Count pagination items
    pagination = soup.find_all(class_=lambda c: c and "page" in str(c).lower())
    
    # Try to find total from URL params shown in pagination links
    page_links = soup.find_all("a", href=lambda h: h and "start=" in h)
    max_start = 0
    for pl in page_links:
        m = re.search(r"start=(\d+)", pl.get("href", ""))
        if m:
            max_start = max(max_start, int(m.group(1)))
    
    if max_start > 0:
        return max_start + 12  # Each page shows 12
    
    return 372  # Fallback based on browser observation


def scrape_all():
    """Scrape all Individual Test Solutions from SHL catalog."""
    session = requests.Session()
    all_assessments = []
    seen_urls = set()
    
    print("Fetching page 1 to determine total count...")
    html = fetch_page(0, session)
    if not html:
        print("Failed to fetch!")
        return []
    
    # Parse first page
    assessments = parse_individual_tests(html)
    print(f"  Found {len(assessments)} assessments on page 1")
    
    for a in assessments:
        if a["url"] not in seen_urls:
            seen_urls.add(a["url"])
            all_assessments.append(a)
    
    total = get_total_count(html)
    print(f"  Estimated total: {total}")
    
    # Scrape remaining pages (12 per page)
    offset = 12
    page_num = 2
    
    while offset < total + 12:  # A bit of buffer
        print(f"Fetching page {page_num} (offset {offset})...")
        time.sleep(0.8)
        
        html = fetch_page(offset, session)
        if not html:
            print(f"  Failed to fetch offset {offset}")
            offset += 12
            page_num += 1
            continue
        
        assessments = parse_individual_tests(html)
        print(f"  Found {len(assessments)} assessments")
        
        if not assessments:
            print("  No assessments found, stopping.")
            break
        
        new_count = 0
        for a in assessments:
            if a["url"] not in seen_urls:
                seen_urls.add(a["url"])
                all_assessments.append(a)
                new_count += 1
        
        print(f"  Added {new_count} new (total so far: {len(all_assessments)})")
        
        if new_count == 0:
            print("  No new assessments, may have reached the end.")
            # Try a couple more pages before stopping
        
        offset += 12
        page_num += 1
    
    return all_assessments


def scrape_detail(assessment: dict, session: requests.Session) -> dict:
    """Scrape detail page for additional info."""
    try:
        r = session.get(assessment["url"], headers=HEADERS, timeout=20)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")
        
        # Extract description - look for main content
        description = ""
        
        # Try various content containers
        for selector in [
            ("div", {"class": lambda c: c and "content" in str(c).lower()}),
            ("div", {"class": lambda c: c and "description" in str(c).lower()}),
            ("div", {"class": lambda c: c and "overview" in str(c).lower()}),
            ("section", {}),
        ]:
            elem = soup.find(*selector)
            if elem:
                text = elem.get_text(separator=" ", strip=True)
                if len(text) > 100:
                    description = text[:2000]
                    break
        
        if not description:
            # Fall back to all paragraphs
            paragraphs = soup.find_all("p")
            texts = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 50]
            description = " ".join(texts[:5])[:2000]
        
        # Extract key job levels/roles if mentioned
        job_levels = []
        text_lower = description.lower()
        for level in ["entry", "graduate", "junior", "mid-level", "senior", "manager", "director", "executive"]:
            if level in text_lower:
                job_levels.append(level)
        
        assessment["description"] = description
        assessment["job_levels"] = job_levels
        
    except Exception as e:
        print(f"  Error fetching detail for {assessment['name']}: {e}")
        assessment["description"] = ""
        assessment["job_levels"] = []
    
    return assessment


if __name__ == "__main__":
    print("=" * 60)
    print("SHL Individual Test Solutions Scraper")
    print("=" * 60)
    
    assessments = scrape_all()
    
    print(f"\nTotal Individual Test Solutions scraped: {len(assessments)}")
    
    # Save raw list
    with open("shl_catalog_raw.json", "w", encoding="utf-8") as f:
        json.dump(assessments, f, indent=2, ensure_ascii=False)
    print("Saved raw catalog to shl_catalog_raw.json")
    
    # Now scrape details
    print("\nScraping detail pages for descriptions...")
    session = requests.Session()
    
    enriched = []
    for i, assessment in enumerate(assessments):
        print(f"  [{i+1}/{len(assessments)}] {assessment['name'][:50]}...")
        enriched_a = scrape_detail(assessment, session)
        enriched.append(enriched_a)
        time.sleep(0.5)
    
    # Save enriched catalog
    with open("shl_catalog.json", "w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2, ensure_ascii=False)
    
    print(f"\nFinal catalog saved to shl_catalog.json")
    print(f"Total: {len(enriched)} Individual Test Solutions")
    
    # Print summary
    print("\nSample entries:")
    for a in enriched[:5]:
        print(f"\n  Name: {a['name']}")
        print(f"  URL: {a['url']}")
        print(f"  Test Type: {a['test_type']} ({a['test_type_names']})")
        print(f"  Remote: {a['remote_testing']}, Adaptive: {a['adaptive_irt']}")
        print(f"  Desc: {a.get('description', '')[:150]}")
