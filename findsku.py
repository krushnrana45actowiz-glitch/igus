
import json
import re
from curl_cffi import requests

def process_skus(url, skus):
    """
    This is the function you want to call right after finding the SKUs.
    """
    print(f"Calling next function for {url} with {len(skus)} SKUs...")
   

with open("product_urls.json", "r", encoding="utf-8") as f:
    urls = json.load(f)

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

common_pattern = r'"(?:sku|PFA_1_AN)"\s*:\s*"([^"]+)"'

print(f"Loaded {len(urls)} URLs. Starting processing...\n")

# 2. Iterate through each URL without storing locally
for index, url in enumerate(urls, 1):
    try:
        print(f"[{index}/{len(urls)}] Fetching: {url}")
        
        response = requests.get(url, headers=headers, impersonate="chrome", timeout=10)
        
        if response.status_code == 200:
            html = response.text
            raw_skus = re.findall(common_pattern, html)
            skus = list(set(raw_skus))  # Deduplicate
            
            # Print the results to the terminal
            print(f"   Found SKUs: {skus}")
            
            process_skus(url, skus)
            
        else:
            print(f"Failed with status code: {response.status_code}")
            
    except Exception as e:
        print(f"  Error processing this URL: {e}")
        
    print("-" * 50)

print("All URLs processed.")