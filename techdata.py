import requests
import json
import os
from findsku import skus
import re
import gzip
session = requests.Session()

headers = {
    'Accept': '*/*',
    'User-Agent': 'Mozilla/5.0',
    'content-type': 'application/json',
    'Origin': 'https://www.igus.com',
}

output_folder = "igus_products"
os.makedirs(output_folder,exist_ok=True)
path = os.path.join(output_folder, "test.json.gz")

with gzip.open(path, "wb") as f:
    f.write(b'{"test":1}')

print("Created:", os.path.abspath(path))

def write_html_direct_gzip(data, file_path):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with gzip.open(file_path, "wb") as f:
        f.write(data)


def url_to_filename(url):
    clean = re.sub(r"[^a-zA-Z0-9]", "_", url)
    return f"{clean}.html.gz"
    
# =====================================================
# 1. PRODUCT API
# =====================================================
def get_product(sku):
    if sku[-1] == 'S':
        sku = sku.replace("-S", '-UNGEBOHRT')
    json_data = {
         'productId': sku,
        'country': 'US',
        'currency': 'USD',
        'deliveryTimeLocale': 'en-US',
        'locale': 'en-US',
    }

    r = session.post(
        'https://www.igus.com/_catalog/api/current-product',
        headers=headers,
        json=json_data
    )
    if r.status_code == 500:
        print("Product API:", r.status_code, r.url, json_data)
    return r.json()


def build_product_url(product_data, sku):
    base = "https://www.igus.com/product"

    slug = product_data.get("slug") or product_data.get("model_id")

    if slug:
        return f"{base}/{slug}?artnr={sku}"

    return f"{base}?artnr={sku}"

# =====================================================
# 2. TECH DATA
# =====================================================
def get_technical_data(sku):

    tech_headers = {
        "Accept": "*/*",
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json",
        "Origin": "https://www.igus.com",
        "Referer": f"https://www.igus.com/product?artnr={sku}",
    }
    if sku[-1] == 'S':
        sku = sku.replace("-S", '-UNGEBOHRT')

    json_data = {
        "productId": sku,
        "technicalDataReferenceEntityId": "drylin_w_rails",
        "withTechnicalDrawings": False,
        "locale": "en-US",
    }

    r = session.post(
        "https://www.igus.com/_catalog/api/product-technical-data",
        headers=tech_headers,
        json=json_data
    )
    # with open("./test.json", 'w', encoding='utf-8') as f:
    #     json.dump(r.json(), f, indent=4)
    
    print(r.url, json_data)
    print("TECH STATUS CODE:", r.status_code)

    try:
        data = r.json()
        
    except Exception:
        return {}

    tech_sections = data.get("technicalData", [])
    attrs = data.get("technicalProductAttributes", {})

    result = {}

    for section in tech_sections:
        section_label = section.get("label", "Unknown")
        section_obj = {}

        for attr in section.get("attributes", []):
            attr_id = attr.get("id")
            if not attr_id:
                continue

            attr_data = attrs.get(attr_id, {})
            value_obj = attr_data.get("value")
            label = attr_data.get("label", attr_id)

            if value_obj is None:
                continue

            if isinstance(value_obj, dict):
                amount = value_obj.get("amount")
                unit = value_obj.get("unit")

                if amount is not None:
                    if unit == "MILLIMETER":
                        value = f"{amount} mm"
                    elif unit == "GRAM":
                        value = f"{amount} g"
                    else:
                        value = f"{amount} {unit}"
                else:
                    value = str(value_obj)
            else:
                value = value_obj

            section_obj[label] = value

        if section_obj:
            result[section_label] = section_obj

    return result


# =====================================================
# 3. DOWNLOAD API
# =====================================================
def get_download_assets(sku):

    download_headers = {
        "Accept": "*/*",
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json",
        "Origin": "https://www.igus.com",
        "Referer": f"https://www.igus.com/product/{sku}",
    }
    if sku[-1] == 'S':
        sku = sku.replace("-S", '-UNGEBOHRT')

    json_data = {
        "productId": sku,
        "locale": "en-US",
    }

    r = session.post(
        "https://www.igus.com/_catalog/api/product-download-assets",
        headers=download_headers,
        json=json_data
    )

    print("DOWNLOAD API:", r.status_code)

    if not r.ok:
        return []

    data = r.json()

    result = []

    for asset in data.get("assets", []):
        for src in asset.get("sources", []):
            uri = src.get("uri")
            if not uri:
                continue

            if uri.startswith("//"):
                uri = "https:" + uri

            result.append({
                "type": src.get("contentType"),
                "key": src.get("key"),
                "description": asset.get("description"),
                "url": uri
            })

    return result


# =====================================================
# 4. BUILD PRODUCT
# =====================================================
def build_product(product_data, tech_data, download_data, sku):
    return {
        "sku": sku,
        "url": f"https://www.igus.com/product?artnr={sku}",
        "id": product_data.get("id"),
        "name": product_data.get("attributes", {}).get("article_label", {}).get("value"),
        "model": product_data.get("model_id"),
        "price": product_data.get("prices", []),
        "technical_data": tech_data,
        "downloads": download_data,
    }


# =====================================================
# 5. SAVE FILE
# =====================================================
def save_to_json_file(data, filename):
    
    filepath = os.path.join(output_folder, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


# =====================================================
# 6. PROCESS SINGLE SKU
# =====================================================
def process_product(sku):
    
    product_data = get_product(sku)
    tech_data = get_technical_data(sku)
    download_data = get_download_assets(sku)
    
    raw_data = {
    "product_api": product_data,
    "technical_data_api": tech_data,
    "download_assets_api": download_data,
    }

    final_product = build_product(product_data, tech_data, download_data, sku)
    raw_path = os.path.join(output_folder, f"{sku}_raw.json.gz")

    write_html_direct_gzip(
        json.dumps(raw_data, ensure_ascii=False, indent=4).encode("utf-8"),
        raw_path
    )
    
    save_to_json_file(final_product, f"{sku}.json")
    gz_path = os.path.join(output_folder, f"{sku}.json.gz")

    write_html_direct_gzip(
        json.dumps(final_product,ensure_ascii=False,indent=4).encode("utf-8"),gz_path)

    print("DONE:", sku)

    return final_product

# =====================================================
# 7. RUN ALL SKU
# =====================================================
results = []

for sku in skus:
    try:
        print("\n======================")
        print("PROCESSING:", sku)
        print("======================")

        results.append(process_product(sku))

    except Exception as e:
        print("FAILED:", sku, e)

print("\nALL DONE")