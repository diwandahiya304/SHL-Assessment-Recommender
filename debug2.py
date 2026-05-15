from bs4 import BeautifulSoup

with open("page1_raw.html", "r", encoding="utf-8") as f:
    content = f.read()

soup = BeautifulSoup(content, "lxml")
tables = soup.find_all("table")

individual_table = None
for t in tables:
    th = t.find("th")
    if th and "Individual Test Solutions" in th.get_text():
        individual_table = t
        break

row = individual_table.find_all("tr")[1]  # First data row
cells = row.find_all("td")
cell1 = cells[1]

print("Cell 1 HTML:", str(cell1))
print()
print("All spans in cell 1:")
for span in cell1.find_all("span"):
    print(f"  classes: {span.get('class')}")
    print(f"  str(class): {str(span.get('class',''))}")

# Try different detection
print()
print("Detection test:")
spans = cell1.find_all("span")
for span in spans:
    classes = span.get("class", [])
    print(f"  classes={classes}, '-yes' in classes: {'-yes' in classes}")
    print(f"  any '-yes' in c: {any('-yes' in c for c in classes)}")
