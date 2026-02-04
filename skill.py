#!/usr/bin/env python3
"""
web-scraper - Extract data from websites for AI agents
Supports: text extraction, links, tables, structured data
"""
import sys
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False

CONFIG_FILE = Path(__file__).parent / "config.json"

def load_config():
    with open(CONFIG_FILE) as f:
        return json.load(f)

def fetch_url(url):
    """Fetch URL content"""
    if not HAS_DEPS:
        return None, "Missing dependencies: pip install requests beautifulsoup4"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        return response.text, None
    except Exception as e:
        return None, str(e)

def extract_text(html):
    """Extract clean text from HTML"""
    soup = BeautifulSoup(html, 'html.parser')
    
    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.decompose()
    
    # Get text
    text = soup.get_text()
    
    # Clean up
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = '\n'.join(chunk for chunk in chunks if chunk)
    
    return text

def extract_links(html, base_url):
    """Extract all links"""
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    
    for link in soup.find_all('a', href=True):
        href = link['href']
        full_url = urljoin(base_url, href)
        text = link.get_text(strip=True)
        links.append({
            'url': full_url,
            'text': text[:100]  # Limit text length
        })
    
    return links

def extract_tables(html):
    """Extract tables as structured data"""
    soup = BeautifulSoup(html, 'html.parser')
    tables = []
    
    for table in soup.find_all('table'):
        rows = []
        for tr in table.find_all('tr'):
            row = []
            for td in tr.find_all(['td', 'th']):
                row.append(td.get_text(strip=True))
            if row:
                rows.append(row)
        if rows:
            tables.append(rows)
    
    return tables

def extract_meta(html):
    """Extract meta tags"""
    soup = BeautifulSoup(html, 'html.parser')
    meta = {}
    
    # Title
    title = soup.find('title')
    if title:
        meta['title'] = title.get_text()
    
    # Meta tags
    for tag in soup.find_all('meta'):
        name = tag.get('name', tag.get('property', ''))
        content = tag.get('content', '')
        if name and content:
            meta[name] = content
    
    return meta

def scrape(url, mode="text"):
    """Main scrape function"""
    html, error = fetch_url(url)
    
    if error:
        return {"error": error}
    
    result = {"url": url, "mode": mode}
    
    if mode == "text":
        result["content"] = extract_text(html)[:5000]  # Limit length
    elif mode == "links":
        result["links"] = extract_links(html, url)[:50]  # Limit count
    elif mode == "tables":
        result["tables"] = extract_tables(html)
    elif mode == "meta":
        result["meta"] = extract_meta(html)
    elif mode == "all":
        result["text"] = extract_text(html)[:3000]
        result["links"] = extract_links(html, url)[:20]
        result["meta"] = extract_meta(html)
    
    return result

def main():
    if not HAS_DEPS:
        print("❌ Missing dependencies!")
        print("Install: pip install requests beautifulsoup4")
        sys.exit(1)
    
    if len(sys.argv) < 2:
        print("🕸️ OpenClaw Web Scraper")
        print("")
        print("Usage:")
        print(f"  {sys.argv[0]} <url> [mode]")
        print("")
        print("Modes:")
        print("  text    - Extract main text (default)")
        print("  links   - Extract all links")
        print("  tables  - Extract tables")
        print("  meta    - Extract meta tags")
        print("  all     - Extract everything")
        print("")
        print("Examples:")
        print(f'  {sys.argv[0]} https://example.com')
        print(f'  {sys.argv[0]} https://example.com links')
        sys.exit(0)
    
    url = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "text"
    
    print(f"🕸️ Scraping: {url}")
    print(f"   Mode: {mode}")
    print("")
    
    result = scrape(url, mode)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
        sys.exit(1)
    
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
