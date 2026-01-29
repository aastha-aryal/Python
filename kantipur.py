import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Target URL - Kantipur is in Nepali
url = 'https://ekantipur.com/'

# Fetch the page
response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(response.text, features='html.parser')

# Find article links - look for headlines
article_sections = soup.select('h1, h2, h3, .news-title, .headline')

trending_urls = []
for section in article_sections[:20]:
    link = section.find('a')
    if link and link.get('href'):
        href = link.get('href')
        if href.startswith('http'):
            full_url = href
        else:
            full_url = 'https://ekantipur.com' + href
        
        if full_url not in trending_urls:
            trending_urls.append(full_url)

# Scrape individual articles
articles_data = []
for article_url in trending_urls[:5]:
    try:
        article_response = requests.get(article_url, headers={'User-Agent': 'Mozilla/5.0'})
        article_soup = BeautifulSoup(article_response.text, features='html.parser')
        
        # Title extraction
        title_elem = article_soup.find('h1') or article_soup.find('title')
        title = title_elem.get_text(strip=True) if title_elem else 'शीर्षक भेटिएन'
        
        # Content extraction - adjust selectors for Kantipur
        content_div = article_soup.find('div', {'class': 'description'}) or article_soup.find('article')
        
        content = ''
        if content_div:
            paragraphs = content_div.find_all('p')
            content = '\n'.join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))
        
        # Date extraction
        date_elem = article_soup.find('span', {'class': 'time'}) or article_soup.find('time')
        date = date_elem.get_text(strip=True) if date_elem else 'मिति भेटिएन'
        
        articles_data.append({
            'title': title,
            'date': date,
            'content': content[:400] + '...' if len(content) > 400 else content,
            'url': article_url,
            'source': 'Kantipur',
            'scraped_at': datetime.now().isoformat(),
            'language': 'nepali'
        })
        
    except Exception as e:
        print(f"Error scraping {article_url}: {e}")

filename = "kantipur_articles.json"
with open(filename, 'w', encoding='utf-8') as f:
    json.dump(articles_data, f, indent=4, ensure_ascii=False)

print(f"Scraped {len(articles_data)} articles from Kantipur")