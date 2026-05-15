from bs4 import BeautifulSoup

with open('page1_raw.html', 'r', encoding='utf-8') as f:
    content = f.read()

soup = BeautifulSoup(content, 'html.parser')
tables = soup.find_all('table')
print(f'Found {len(tables)} tables')

for i, t in enumerate(tables):
    heading = t.find('th')
    heading_text = heading.get_text(strip=True) if heading else None
    print(f'\nTable {i}: heading={heading_text}')
    rows = t.find_all('tr')
    print(f'  Rows: {len(rows)}')
    
    # Get all column headers
    headers = []
    header_row = t.find('tr')
    if header_row:
        for th in header_row.find_all('th'):
            headers.append(th.get_text(strip=True))
    print(f'  Headers: {headers}')
    
    # Show first 3 data rows in detail
    data_rows = [r for r in rows if not r.find('th')]
    for row in data_rows[:3]:
        print(f'\n  --- Row ---')
        cells = row.find_all('td')
        for j, cell in enumerate(cells):
            text = cell.get_text(strip=True)
            link = cell.find('a')
            imgs = cell.find_all('img')
            
            print(f'  Cell {j}: text="{text[:80]}"')
            if link:
                href = link.get('href', '')
                link_text = link.get_text(strip=True)
                print(f'    Link: href="{href}" text="{link_text[:60]}"')
            for img in imgs:
                alt = img.get('alt', '')
                src = img.get('src', '')[:60]
                print(f'    Img: alt="{alt}" src="{src}"')
