"""
Web Scraper for European Regulated Assets
Scrapes stock lists from topforeignstocks.com and other sources
"""

import requests
from bs4 import BeautifulSoup
import re
import time
import logging

logger = logging.getLogger(__name__)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

# Source URLs for each country/market
SCRAPE_SOURCES = {
    "france": {
        "url": "https://topforeignstocks.com/stock-lists/the-complete-list-of-listed-companies-in-france/",
        "country": "FR",
        "market": "euronext_paris",
        "suffix": ".PA",
        "currency": "EUR"
    },
    "germany": {
        "url": "https://topforeignstocks.com/stock-lists/the-list-of-listed-companies-in-germany/",
        "country": "DE",
        "market": "xetra",
        "suffix": ".DE",
        "currency": "EUR"
    },
    "netherlands": {
        "url": "https://topforeignstocks.com/listed-companies-lists/the-complete-list-of-listed-companies-in-the-netherlands/",
        "country": "NL",
        "market": "euronext_amsterdam",
        "suffix": ".AS",
        "currency": "EUR"
    },
    "belgium": {
        "url": "https://topforeignstocks.com/the-complete-list-of-listed-companies-on-the-euronext-brussels-exchange-in-belgium/",
        "country": "BE",
        "market": "euronext_brussels",
        "suffix": ".BR",
        "currency": "EUR"
    },
    "spain": {
        "url": "https://topforeignstocks.com/listed-companies-lists/the-complete-list-of-companies-listed-on-the-madrid-stock-exchange-in-spain/",
        "country": "ES",
        "market": "bolsa_madrid",
        "suffix": ".MC",
        "currency": "EUR"
    },
    "italy": {
        "url": "https://topforeignstocks.com/listed-companies-lists/the-complete-list-of-companies-listed-on-the-italian-stock-exchange/",
        "country": "IT",
        "market": "borsa_italiana",
        "suffix": ".MI",
        "currency": "EUR"
    },
    "portugal": {
        "url": "https://topforeignstocks.com/listed-companies-lists/the-complete-list-of-companies-listed-on-the-euronext-lisbon-stock-exchange-in-portugal/",
        "country": "PT",
        "market": "euronext_lisbon",
        "suffix": ".LS",
        "currency": "EUR"
    },
    "switzerland": {
        "url": "https://topforeignstocks.com/listed-companies-lists/the-complete-list-of-companies-listed-on-the-swiss-stock-exchange/",
        "country": "CH",
        "market": "six_swiss",
        "suffix": ".SW",
        "currency": "CHF"
    },
}

def scrape_topforeignstocks(source_config):
    """
    Scrape stock list from topforeignstocks.com
    Returns list of dicts with ticker, name, country, market, currency
    """
    url = source_config["url"]
    country = source_config["country"]
    market = source_config["market"]
    suffix = source_config["suffix"]
    currency = source_config["currency"]
    
    stocks = []
    
    try:
        logger.info(f"Scraping {country} from {url}")
        response = requests.get(url, headers=HEADERS, timeout=60)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find the tablepress table
        table = soup.find('table', {'class': 'tablepress'})
        if not table:
            logger.warning(f"No table found for {country}")
            return stocks
        
        rows = table.find_all('tr')[1:]  # Skip header row
        
        for row in rows:
            cols = row.find_all('td')
            if len(cols) >= 3:
                # Column 0: S.No, Column 1: Company Name, Column 2: Ticker
                name = cols[1].get_text(strip=True)
                
                # Extract ticker from link or text
                ticker_cell = cols[2]
                link = ticker_cell.find('a')
                if link:
                    ticker = link.get_text(strip=True)
                else:
                    ticker = ticker_cell.get_text(strip=True)
                
                # Clean ticker
                ticker = ticker.strip()
                
                # Validate ticker has correct suffix
                if ticker and name and suffix.lower() in ticker.lower():
                    # Normalize ticker to uppercase
                    ticker = ticker.upper()
                    
                    stocks.append({
                        'ticker': ticker,
                        'name': name,
                        'type': 'action',  # Default to stock
                        'market': market,
                        'country': country,
                        'currency': currency,
                        'sector': None,
                        'index_membership': [],
                        'isin': None
                    })
        
        logger.info(f"Found {len(stocks)} stocks for {country}")
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error scraping {country}: {e}")
    except Exception as e:
        logger.error(f"Error parsing {country}: {e}")
    
    return stocks


def scrape_all_european_stocks():
    """
    Scrape all European stock markets
    Returns combined list of all stocks
    """
    all_stocks = []
    
    for country_name, source_config in SCRAPE_SOURCES.items():
        logger.info(f"Processing {country_name}...")
        stocks = scrape_topforeignstocks(source_config)
        all_stocks.extend(stocks)
        
        # Be nice to the server
        time.sleep(2)
    
    logger.info(f"Total stocks scraped: {len(all_stocks)}")
    return all_stocks


def enrich_with_sector_info(stocks):
    """
    Optionally enrich stock data with sector info from yfinance
    This is slow, so only do for a subset or skip
    """
    import yfinance as yf
    
    enriched = 0
    for stock in stocks[:100]:  # Limit to first 100 for speed
        try:
            ticker_info = yf.Ticker(stock['ticker']).info
            if ticker_info:
                stock['sector'] = ticker_info.get('sector')
                stock['isin'] = ticker_info.get('isin')
                enriched += 1
        except Exception:
            pass
        
        time.sleep(0.1)  # Rate limit
    
    logger.info(f"Enriched {enriched} stocks with sector info")
    return stocks


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Test scraping
    stocks = scrape_all_european_stocks()
    
    print(f"\n=== Summary ===")
    print(f"Total stocks: {len(stocks)}")
    
    # Count by country
    by_country = {}
    for s in stocks:
        c = s['country']
        by_country[c] = by_country.get(c, 0) + 1
    
    for country, count in sorted(by_country.items()):
        print(f"  {country}: {count}")
