import json
import glob
import csv

def create_map():
    json_files = glob.glob("*.json")
    mapping = []

    for file in json_files:
        with open(file, 'r') as f:
            data = json.load(f)
            records = data.get('result', {}).get('records', [])
            for page in records:
                if page.get('status') == 'completed':
                    mapping.append({
                        'old_url': page['url'],
                        'title': page.get('json', {}).get('title', 'Untitled'),
                        'topic': page.get('json', {}).get('topic', 'General')
                    })

    with open('migration_map.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['old_url', 'title', 'topic'])
        writer.writeheader()
        writer.writerows(mapping)
    
    print(f"Sitemap created with {len(mapping)} entries in migration_map.csv")

if __name__ == "__main__":
    create_map()
