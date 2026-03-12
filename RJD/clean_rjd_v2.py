import json
import os
import re
import requests
import glob

# Configuration
MD_DIR = 'rjd_markdown_files'
IMG_DIR = 'rjd_images'
HEADERS = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}

for d in [MD_DIR, IMG_DIR]:
    if not os.path.exists(d): os.makedirs(d)

def slugify(text):
    return re.sub(r'[\W_]+', '_', text).lower()

def download_image(url, folder):
    try:
        clean_url = url.split('/v1/')[0] if '/v1/' in url else url
        filename = url.split('/')[-1].split('~')[0]
        if not any(filename.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp']):
            filename += ".png"
        filepath = os.path.join(folder, filename)
        if not os.path.exists(filepath):
            response = requests.get(url, headers=HEADERS, timeout=10)
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                return filename
    except:
        pass
    return None

def process_all_batches():
    # Find all JSON files in the current directory
    json_files = glob.glob("*.json")
    
    for input_file in json_files:
        print(f"--- Processing {input_file} ---")
        with open(input_file, 'r') as f:
            data = json.load(f)

        records = data.get('result', {}).get('records', [])
        for page in records:
            if page.get('status') == 'completed':
                title = page.get('json', {}).get('title') or "untitled"
                filename = f"{slugify(title[:50])}.md"
                markdown_content = page.get('markdown', '')

                wix_images = re.findall(r'https://static\.wixstatic\.com/media/[^\s\)]+', markdown_content)
                for img_url in set(wix_images):
                    download_image(img_url, IMG_DIR)

                with open(os.path.join(MD_DIR, filename), 'w') as md_file:
                    md_file.write(f"---\ntitle: {title}\nurl: {page['url']}\n---\n\n")
                    md_file.write(markdown_content)
        
    print("Done! All batches processed.")

if __name__ == "__main__":
    process_all_batches()
