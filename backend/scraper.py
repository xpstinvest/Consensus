"""
Web Scraper for European Regulated Assets
Scrapes stock lists from topforeignstocks.com and other sources
Also scrapes ETFs using yfinance validation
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

# Comprehensive list of European ETF tickers to validate
EUROPEAN_ETF_TICKERS = [
    # ===== FRANCE (.PA) - Euronext Paris =====
    # Amundi World/Global
    "CW8.PA", "EWLD.PA", "MWRD.PA", "LCWD.PA",
    # Amundi USA
    "500.PA", "PE500.PA", "PUST.PA", "PANX.PA", "CL2.PA", "LQQ.PA", "UST.PA",
    # Amundi Europe
    "TNO.PA", "C40.PA", "CACC.PA", "CE8.PA", "CD8.PA", "C50.PA", "CG1.PA",
    # Amundi Emerging
    "PAEEM.PA", "AEEM.PA", "PAASI.PA",
    # Amundi Bond
    "OBLI.PA", "AGGH.PA", "CORP.PA",
    # Amundi Sector
    "TNH.PA", "TNF.PA", "TNOW.PA", "HLT.PA", "EPRE.PA", "LVE.PA",
    # Lyxor/Amundi leveraged
    "BX4.PA", "LVC.PA", "CAL.PA", "SHC.PA",
    # BNP Easy
    "ESE.PA", "EEA.PA", "EESM.PA", "EEWC.PA", "EEMU.PA", "EEE.PA",
    # Amundi PEA
    "PTPXE.PA", "PJPN.PA", "PLEM.PA", "PLEM.PA",
    
    # ===== GERMANY (.DE) - Xetra =====
    # iShares Core
    "EUNL.DE", "EXW1.DE", "EXS1.DE", "EXSA.DE", "EXSI.DE",
    "SXRV.DE", "IS3N.DE", "IBCX.DE", "IQQH.DE", "SXRS.DE", "SXRW.DE",
    # iShares Regional
    "IQQE.DE", "IQQW.DE", "IQQY.DE", "EUNM.DE", "SXR8.DE",
    # iShares Sector
    "EXV6.DE", "EXV1.DE", "EXV3.DE", "EXV4.DE", "EXV5.DE",
    "EXH1.DE", "EXH4.DE", "EXH5.DE", "EXH6.DE", "EXH7.DE",
    # iShares Bond
    "IBGS.DE", "IBTS.DE", "IBCS.DE", "EUNI.DE", "SXRJ.DE",
    # Xtrackers
    "XDWD.DE", "XDWL.DE", "XD9U.DE", "XMWO.DE", "XMEU.DE", "XMEM.DE",
    "DBXN.DE", "DBXJ.DE", "DBXA.DE", "DBXE.DE", "DBXS.DE",
    # Lyxor Germany
    "LYY7.DE", "LYY8.DE", "LYYA.DE", "LYYB.DE",
    # Invesco
    "SC0K.DE", "SC0P.DE", "EQQQ.DE",
    # SPDR
    "SPPW.DE", "SPYY.DE", "SPYW.DE",
    # Vanguard
    "VGWD.DE", "VWRL.DE", "VUSA.DE", "VEUR.DE",
    
    # ===== NETHERLANDS (.AS) - Euronext Amsterdam =====
    "VWRL.AS", "VUSA.AS", "VEUR.AS", "VGWD.AS", "VGWE.AS",
    "VWCE.AS", "VEMT.AS", "VHYL.AS",
    "IWDA.AS", "EMIM.AS", "IEMA.AS",
    "CSPX.AS", "SXR8.AS",
    
    # ===== ITALY (.MI) - Borsa Italiana =====
    "SWDA.MI", "EIMI.MI", "ISF.MI", "IEEM.MI", "IJPN.MI",
    
    # ===== UK (.L) - London Stock Exchange =====
    "VWRL.L", "VWRP.L", "VUSA.L", "VUAG.L", "VUKE.L",
    "ISF.L", "SWDA.L", "IWDP.L", "IITU.L",
    "CSPX.L", "EQQQ.L",
    
    # ===== SWITZERLAND (.SW) - SIX =====
    "SPICHA.SW", "SMMCHA.SW", "VWRL.SW",
]

# Source URLs for each country/market (stocks)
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


def get_market_from_ticker(ticker):
    """Determine market and country from ticker suffix"""
    suffix_map = {
        '.PA': ('euronext_paris', 'FR', 'EUR'),
        '.DE': ('xetra', 'DE', 'EUR'),
        '.AS': ('euronext_amsterdam', 'NL', 'EUR'),
        '.BR': ('euronext_brussels', 'BE', 'EUR'),
        '.MI': ('borsa_italiana', 'IT', 'EUR'),
        '.MC': ('bolsa_madrid', 'ES', 'EUR'),
        '.LS': ('euronext_lisbon', 'PT', 'EUR'),
        '.L': ('lse', 'GB', 'GBP'),
        '.SW': ('six_swiss', 'CH', 'CHF'),
    }
    
    for suffix, (market, country, currency) in suffix_map.items():
        if ticker.upper().endswith(suffix):
            return market, country, currency
    
    return 'unknown', 'XX', 'EUR'


def scrape_etfs_via_yfinance():
    """
    Scrape ETF data using yfinance to validate tickers
    Returns list of valid ETFs with metadata
    """
    import yfinance as yf
    
    valid_etfs = []
    total = len(EUROPEAN_ETF_TICKERS)
    
    logger.info(f"Validating {total} ETF tickers via yfinance...")
    
    for i, ticker in enumerate(EUROPEAN_ETF_TICKERS):
        try:
            etf = yf.Ticker(ticker)
            info = etf.info
            
            name = info.get('longName') or info.get('shortName') or ''
            
            if name and len(name) > 2:
                market, country, currency = get_market_from_ticker(ticker)
                
                valid_etfs.append({
                    'ticker': ticker.upper(),
                    'name': name,
                    'type': 'etf',
                    'market': market,
                    'country': country,
                    'currency': info.get('currency', currency),
                    'sector': info.get('category', 'ETF'),
                    'isin': info.get('isin'),
                    'index_membership': []
                })
                
                if (i + 1) % 20 == 0:
                    logger.info(f"Progress: {i + 1}/{total} ETFs validated")
            
            time.sleep(0.15)  # Rate limiting
            
        except Exception as e:
            logger.debug(f"Skipping {ticker}: {e}")
            continue
    
    logger.info(f"Total valid ETFs: {len(valid_etfs)}")
    return valid_etfs


def scrape_all_european_assets():
    """
    Scrape both stocks and ETFs
    Returns combined list
    """
    all_assets = []
    
    # Scrape stocks
    logger.info("=== Scraping Stocks ===")
    stocks = scrape_all_european_stocks()
    all_assets.extend(stocks)
    
    # Scrape ETFs
    logger.info("=== Scraping ETFs ===")
    etfs = scrape_etfs_via_yfinance()
    all_assets.extend(etfs)
    
    logger.info(f"Total assets: {len(all_assets)} ({len(stocks)} stocks, {len(etfs)} ETFs)")
    return all_assets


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
    
    # Test scraping stocks and ETFs
    print("=== Scraping Stocks ===")
    stocks = scrape_all_european_stocks()
    
    print(f"\n=== Scraping ETFs ===")
    etfs = scrape_etfs_via_yfinance()
    
    print(f"\n=== Summary ===")
    print(f"Total stocks: {len(stocks)}")
    print(f"Total ETFs: {len(etfs)}")
    print(f"Grand total: {len(stocks) + len(etfs)}")
    
    # Count by country for stocks
    by_country_stocks = {}
    for s in stocks:
        c = s['country']
        by_country_stocks[c] = by_country_stocks.get(c, 0) + 1
    
    print("\nStocks by country:")
    for country, count in sorted(by_country_stocks.items()):
        print(f"  {country}: {count}")
    
    # Count by country for ETFs
    by_country_etfs = {}
    for e in etfs:
        c = e['country']
        by_country_etfs[c] = by_country_etfs.get(c, 0) + 1
    
    print("\nETFs by country:")
    for country, count in sorted(by_country_etfs.items()):
        print(f"  {country}: {count}")
