import math
import json
import requests
import jmespath
from parsel import Selector
from urllib.parse import urljoin


# ============================================================
# GROUP A: 3 paginated HTML categories
# (lead-screw-driven-linear-actuators, belt-driven-linear-actuators,
#  linear-guide) -- same igus029Produktkachel xpath, data-driven loop.
# ============================================================

BASE_URL = "https://www.igus.com"

HTML_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
    'X-Requested-With': 'XMLHttpRequest',
}

HTML_PAGE_SIZE = 15

HTML_CATEGORIES = [
    {
        "name": "lead-screw-driven-linear-actuators",
        "total_products": 54,
        "page1_url": "https://www.igus.com/drylin-e/lead-screw-driven-linear-actuators",
        "next_pages_url": "https://www.igus.com/drylin-e/products/301730",
    },
    {
        "name": "belt-driven-linear-actuators",
        "total_products": 25,
        "page1_url": "https://www.igus.com/drylin-e/belt-driven-linear-actuators",
        "next_pages_url": "https://www.igus.com/drylin-e/products/301731",
    },
    {
        "name": "linear-guide",
        "total_products": 386,
        "page1_url": "https://www.igus.com/drylin/linear-guide",
        "next_pages_url": "https://www.igus.com/drylin/products/300828",
    },
]


def scrape_html_category(category):
    """
    Scrapes a single paginated HTML category using the shared
    igus029Produktkachel xpath. Same logic as your original
    3 scripts, just parameterized.
    """
    name = category["name"]
    total_products = category["total_products"]
    page1_url = category["page1_url"]
    next_pages_url = category["next_pages_url"]

    total_pages = math.ceil(total_products / HTML_PAGE_SIZE)

    all_urls = []

    for page in range(1, total_pages + 1):
        params = {
            'sort': '3',
            'inch': 'false',
            'page': str(page)
        }

        if page == 1:
            response = requests.get(page1_url, headers=HTML_HEADERS)
        else:
            response = requests.get(next_pages_url, params=params, headers=HTML_HEADERS)

        if response.status_code == 200:
            html_data = Selector(response.text)

            hrefs = html_data.xpath(
                "//div[contains(@class,'igus029Produktkachel')]"
                "//a[contains(@class,'igus029Produktkachel__header')]/@href"
            ).getall()

            full_urls = [urljoin(BASE_URL, h) for h in hrefs]
            all_urls.extend(full_urls)

            print(f"[{name}] Page {page} -> {len(full_urls)} URLs")
        else:
            print(f"[{name}] Failed page", page, response.status_code)

    deduped = list(dict.fromkeys(all_urls))
    print(f"[{name}] TOTAL URLs: {len(deduped)}\n")

    return deduped


def scrape_all_html_categories():
    """Runs scrape_html_category() for every entry in HTML_CATEGORIES."""
    urls = []
    for category in HTML_CATEGORIES:
        print("=" * 60)
        print(f"Category: {category['name']}")
        print("=" * 60)
        urls.extend(scrape_html_category(category))
    return urls


# ============================================================
# GROUP B: 2 JSON-API POST categories with pagination
# (drylin_lead_screw_technology, motors) -- logic unchanged
# from your combined_scraper.py.
# ============================================================

def scrape_lead_screw():
    cookies = {
        'igus_locale': 'en-US',
        '_evga_1ed9': '{%22uuid%22:%2251d4cf66875117bd%22}',
        '_sfid_820f': '{%22anonymousId%22:%2251d4cf66875117bd%22%2C%22consents%22:[]}',
        '_fbp': 'fb.1.1781696664269.357732625230966434',
        '_twpid': 'tw.1781696664338.235422072348200376',
        '_gcl_au': '1.1.551316503.1781696664',
        'stg_returning_visitor': 'Wed%2C%2017%20Jun%202026%2012:11:44%20GMT',
        '_gid': 'GA1.2.678794213.1781766467',
        'specificga': 'GA1.2.713769641.1781707669',
        'specificga_gid': 'GA1.2.509247264.1781766467',
        'rollupga': 'GA1.2.713769641.1781707669',
        'rollupga_gid': 'GA1.2.1789875856.1781766467',
        'CookiesInfo': '1',
        'isMyIgusAuthenticated': 'false',
        'cebs': '1',
        'DomainUserMapping': 'isLocalPriceDomain=1&uc=in&ud=www.igus.in&ucn=India',
        '_ce.clock_data': '1279%2C152.58.60.78%2C1%2C16fee37559dbd42b448204446d02089f%2CChrome%2CIN',
        'Global_SessionId': 'tjnpiqbp1uezrijnyt2nnk4y',
        'ASP.NET_SessionId': 'mn20ms4gfnlm22qe25wtmv0m',
        'stg_traffic_source_priority': '1',
        '_clck': 'b5pqry%5E2%5Eg71%5E1%5E2359',
        '_ga_2EYPKJ5T8T': 'GS2.2.s1781844644$o3$g1$t1781844853$j60$l0$h0',
        '_ga_7YN4G92YEY': 'GS2.1.s1781844643$o5$g1$t1781844853$j60$l0$h0',
        '_ga': 'GA1.1.713769641.1781707669',
        '_ga_Y5KY8VD3FH': 'GS2.1.s1781844643$o6$g1$t1781844853$j59$l0$h1694020480',
        '_pk_id.6cffafdd-f01c-4312-8dae-3ec1d1be0771.532d': 'fb6444f81dd836a1.1781696665.10.1781849043.1781844645.',
        '_pk_ses.6cffafdd-f01c-4312-8dae-3ec1d1be0771.532d': '*',
        'server': '1',
        '_ce.s': 'v~ea5601010c6a43d65b57eceb1c2b283898721fe4~vir~returning~lva~1781849072077~vpv~1~v11ls~ac92dab0-6ba4-11f1-8f74-7bd3c278797f~vdva~1781913599999~v11.cs~479239~v11.s~ac92dab0-6ba4-11f1-8f74-7bd3c278797f~v11.vs~ea5601010c6a43d65b57eceb1c2b283898721fe4~v11.sla~1781849043938~v11.ws~1~v11.wr~1~v11e~1~v11nv~0~lcw~1781849146392',
        'cebsp_': '17',
        '_clsk': 's7y70h%5E1781849146872%5E12%5E1%5Er.clarity.ms%2Fcollect',
        'stg_last_interaction': 'Fri%2C%2019%20Jun%202026%2006:05:52%20GMT',
        '_uetsid': 'e325bc306a4111f1bd9519f1941aaad0',
        '_uetvid': 'e325f5f06a4111f1b980fda9d61792c1',
    }

    headers = {
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Connection': 'keep-alive',
        'Origin': 'https://www.igus.com',
        'Referer': 'https://www.igus.com/dryspin/leadscrew-technology/2?unit_system=metric',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
        'content-type': 'application/json',
        'sec-ch-ua': '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'x-xsrf-token': '',
    }

    base_url = "https://www.igus.com/product/"

    json_data = {
        'category': 'drylin_lead_screw_technology',
        'sort': 'manual',
        'locale': 'en-US',
        'priceCountry': 'US',
        'measurement': 'Metric',
        'unitSystem': 'metric',
        'page': 1,
        'values': {},
    }

    all_urls = []

    response = requests.post(
        'https://www.igus.com/_catalog/api/category',
        cookies=cookies,
        headers=headers,
        json=json_data
    )

    data = response.json()

    total_products = data.get("totalProducts") or data.get("total") or 0
    page_size = len(data.get("products", []))

    if page_size == 0:
        print("No products found")
        return all_urls

    total_pages = math.ceil(total_products / page_size)

    print("Total Products:", total_products)
    print("Page Size:", page_size)
    print("Total Pages:", total_pages)

    for page in range(1, total_pages + 1):

        json_data = json_data.copy()
        json_data["page"] = page

        response = requests.post(
            'https://www.igus.com/_catalog/api/category',
            cookies=cookies,
            headers=headers,
            json=json_data
        )

        data = response.json()

        slugs = jmespath.search("products[].slug", data)

        if not slugs:
            break

        page_urls = [base_url + slug for slug in slugs]
        all_urls.extend(page_urls)

        print(f"Page {page} -> {len(page_urls)} products")

    print("\nTOTAL PRODUCTS FOUND:", len(all_urls))

    for url in all_urls:
        print(url)

    return all_urls


def scrape_motors():
    cookies = {
        'igus_locale': 'en-US',
        '_twpid': 'tw.1781678987215.255325565694921908',
        '_evga_1ed9': '{%22uuid%22:%22844860446fa43c8b%22}',
        '_sfid_820f': '{%22anonymousId%22:%22844860446fa43c8b%22%2C%22consents%22:[]}',
        'cebs': '1',
        '_gcl_au': '1.1.1639317770.1781678988',
        '_fbp': 'fb.1.1781678989186.278782066179561182',
        'isMyIgusAuthenticated': 'false',
        'ASP.NET_SessionId': 'lp2vfxlu40ftfpltlcfqhwig',
        '_gid': 'GA1.2.500355735.1781680308',
        'specificga': 'GA1.2.1456111484.1781680308',
        'specificga_gid': 'GA1.2.15824075.1781680308',
        'rollupga': 'GA1.2.1456111484.1781680308',
        'rollupga_gid': 'GA1.2.2072046249.1781680309',
        'CookiesInfo': '1',
        'PriceDomainInfo': '1',
        'stg_returning_visitor': 'Wed%2C%2017%20Jun%202026%2010:23:48%20GMT',
        '_ce.clock_data': '42%2C14.96.104.183%2C1%2C16fee37559dbd42b448204446d02089f%2CChrome%2CIN',
        'DomainUserMapping': 'isLocalPriceDomain=1&uc=in&ud=www.igus.in&ucn=India',
        'Global_SessionId': '2a0nosepuc0z1nrm4z443502',
        'stg_traffic_source_priority': '1',
        '_clck': '1x3j7q1%5E2%5Eg71%5E1%5E2359',
        '_pk_id.6cffafdd-f01c-4312-8dae-3ec1d1be0771.532d': 'c9362987619817d1.1781678988.13.1781850371.1781843568.',
        '_pk_ses.6cffafdd-f01c-4312-8dae-3ec1d1be0771.532d': '*',
        '_ga': 'GA1.1.1456111484.1781680308',
        '_ga_2EYPKJ5T8T': 'GS2.2.s1781850377$o9$g1$t1781850414$j23$l0$h0',
        '_ga_Y5KY8VD3FH': 'GS2.1.s1781850377$o11$g1$t1781850420$j60$l0$h975502871',
        '_ga_7YN4G92YEY': 'GS2.1.s1781850377$o11$g1$t1781850421$j31$l0$h0',
        'server': '1',
        '_ce.s': 'v~a628a51c5b9b18317a9e7d03ee4ddb6d0e022f40~vir~returning~lva~1781850506468~vpv~0~v11ls~c42cb210-6ba7-11f1-a6a1-8db636355302~vdva~1781913599999~v11.cs~479239~v11.s~c42cb210-6ba7-11f1-a6a1-8db636355302~v11.vs~a628a51c5b9b18317a9e7d03ee4ddb6d0e022f40~v11.sla~1781850372024~v11.ws~1~v11.wr~1~v11e~1~v11nv~0~lcw~1781850506470',
        '_clsk': '1h6ercf%5E1781850507549%5E102%5E1%5En.clarity.ms%2Fcollect',
        'stg_last_interaction': 'Fri%2C%2019%20Jun%202026%2006:28:53%20GMT',
        '_uetsid': 'bba1fac06a1811f18a87ed346cf71b1b',
        '_uetvid': 'bba26d806a1811f1a3d48f1f63b542a1',
        'cebsp_': '243',
    }

    headers = {
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Connection': 'keep-alive',
        'Origin': 'https://www.igus.com',
        'Referer': 'https://www.igus.com/e-motors/electric-motors/2',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
        'content-type': 'application/json',
        'sec-ch-ua': '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'x-xsrf-token': '',
    }

    json_data = {
        'category': 'motors',
        'sort': 'manual',
        'locale': 'en-US',
        'priceCountry': 'US',
        'measurement': None,
        'unitSystem': 'imperial',
        'page': 1,
        'values': {},
    }

    response = requests.post('https://www.igus.com/_catalog/api/category', cookies=cookies, headers=headers, json=json_data)
    base_url = "https://www.igus.com/product/"

    data = response.json()
    all_urls = []

    total_products = data.get("totalProducts") or data.get("total") or 0
    page_size = len(data.get("products", []))

    if page_size == 0:
        print("No products found")
        return all_urls

    total_pages = math.ceil(total_products / page_size)

    print("Total Products:", total_products)
    print("Page Size:", page_size)
    print("Total Pages:", total_pages)

    for page in range(1, total_pages + 1):

        json_data = json_data.copy()
        json_data["page"] = page

        response = requests.post(
            'https://www.igus.com/_catalog/api/category',
            cookies=cookies,
            headers=headers,
            json=json_data
        )

        data = response.json()

        slugs = jmespath.search("products[].slug", data)

        if not slugs:
            break

        page_urls = [base_url + slug for slug in slugs]
        all_urls.extend(page_urls)

        print(f"Page {page} -> {len(page_urls)} products")

    print("\nTOTAL PRODUCTS FOUND:", len(all_urls))

    for url in all_urls:
        print(url)

    return all_urls


# ============================================================
# MAIN: run all 5 categories, combine into ONE flat JSON list
# ============================================================
if __name__ == "__main__":
    combined_urls = []

    print("#" * 60)
    print("GROUP A: Paginated HTML categories (3)")
    print("#" * 60)
    combined_urls.extend(scrape_all_html_categories())

    print("#" * 60)
    print("GROUP B: drylin_lead_screw_technology (JSON API)")
    print("#" * 60)
    combined_urls.extend(scrape_lead_screw())

    print("\n" + "#" * 60)
    print("GROUP B: motors (JSON API)")
    print("#" * 60)
    combined_urls.extend(scrape_motors())

    print("\n" + "=" * 60)
    print("FINAL COMBINED RESULTS")
    print("=" * 60)
    print("TOTAL URLS ACROSS ALL 5 CATEGORIES:", len(combined_urls))

    with open("product_urls.json", "w", encoding="utf-8") as f:
        json.dump(combined_urls, f, indent=2)

    print(combined_urls)
    print("\nSaved all URLs to all_product_urls.json")