"""Check what the remote testing cell actually contains in the HTML"""
from bs4 import BeautifulSoup

with open("page1_raw.html", "r", encoding="utf-8") as f:
    content = f.read()

soup = BeautifulSoup(content, "lxml")
tables = soup.find_all("table")

# Get Individual Test Solutions table
individual_table = None
for t in tables:
    th = t.find("th")
    if th and "Individual Test Solutions" in th.get_text():
        individual_table = t
        break

rows = individual_table.find_all("tr") if individual_table else []
print(f"Rows in Individual table: {len(rows)}")

# Show cells 1 and 2 (remote and adaptive)
for row in rows[1:6]:
    cells = row.find_all("td")
    if len(cells) >= 3:
        name = cells[0].get_text(strip=True)[:40]
        remote_cell = cells[1]
        adaptive_cell = cells[2]
        
        # Show raw HTML of remote cell
        remote_html = str(remote_cell)[:200]
        adaptive_html = str(adaptive_cell)[:200]
        remote_text = remote_cell.get_text()
        adaptive_text = adaptive_cell.get_text()
        
        print(f"\n{name}")
        print(f"  Remote HTML: {remote_html}")
        print(f"  Remote text: '{remote_text}'")
        print(f"  Adaptive HTML: {adaptive_html}")
