import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import json
import re

# Dictionary to store scraped data
collected_data = {}

def is_valid(url):
    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)

def crawl(url, visited, max_depth, current_depth=0):
    if current_depth > max_depth:
        return
    if url in visited:
        return
    
    print(f"\nCrawling: {url} (depth {current_depth})")
    visited.add(url)
    
    # Skip PDF URLs
    if url.lower().endswith(".pdf"):
        print(f"Skipping PDF: {url}")
        return

    try:
        response = requests.get(url, timeout=5)
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        return
    
    if response.status_code != 200:
        print(f"Non-200 status code for {url}: {response.status_code}")
        return
    
    soup = BeautifulSoup(response.text, "html.parser")
    
    title = soup.title.string.strip() if soup.title else "No Title"
    print(f"Title: {title}")
    
    page_text = soup.get_text(separator="\n").strip()
    
    collected_data[url] = {
        "title": title,
        "text": page_text
    }
    
    # find all internal links
    base_url = "{0.scheme}://{0.netloc}".format(urlparse(url))
    links = set()
    for a_tag in soup.find_all("a", href=True):
        link = a_tag['href']
        absolute_link = urljoin(url, link)
        # valid and within domain
        if is_valid(absolute_link) and absolute_link.startswith(base_url):
            links.add(absolute_link)
    
    print(f"Found {len(links)} internal links on {url}")
    
    # Recursively crawl
    for link in links:
        if link not in visited:
            time.sleep(1)  # avoid rate issues
            crawl(link, visited, max_depth, current_depth + 1)

def clean_text(text):
    cleaned = re.sub(r'\s+', ' ', text)
    return cleaned.strip()

if __name__ == "__main__":
    # Set the starting URL for crawling
    start_url = "https://mckinley.illinois.edu"
    visited = set()
    max_depth = 0  # Adjust as needed; 0 will only fetch the start_url
    
    # Start crawling
    crawl(start_url, visited, max_depth)
    
    # Clean the collected data
    for url, content in collected_data.items():
        if "text" in content:
            content["text"] = clean_text(content["text"])
        if "title" in content:
            content["title"] = clean_text(content["title"])
    
    # Save the cleaned data to the backend data directory
    import os
    output_dir = os.path.join(os.path.dirname(__file__), "..", "backend", "data")
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "scraped_data_clean.json")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(collected_data, f, ensure_ascii=False, indent=4)
    
    print(f"\nCleaned data has been written to {output_file}. Total pages scraped: {len(collected_data)}")