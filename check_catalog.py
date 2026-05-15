import json
try:
    with open('shl_catalog_raw.json','r') as f:
        data = json.load(f)
    print(f'Raw catalog: {len(data)} assessments')
    for a in data[:5]:
        print(f"  {a['name']} | {a['test_type']}")
except Exception as e:
    print(f'Error: {e}')
