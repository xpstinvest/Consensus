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


def scrape_us_stocks():
    """
    Scrape US stocks from Wikipedia (S&P 500, NASDAQ-100, Dow Jones) 
    """
    all_stocks = {}
    
    # S&P 500
    try:
        logger.info("Scraping S&P 500...")
        url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
        resp = requests.get(url, headers=HEADERS, timeout=30)
        soup = BeautifulSoup(resp.text, 'html.parser')
        table = soup.find('table', {'id': 'constituents'})
        if table:
            rows = table.find_all('tr')[1:]
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 4:
                    ticker = cols[0].text.strip()
                    name = cols[1].text.strip()
                    sector = cols[2].text.strip()
                    if ticker and name:
                        all_stocks[ticker] = {
                            "ticker": ticker,
                            "name": name,
                            "type": "Stock",
                            "market": "NYSE/NASDAQ",
                            "country": "US",
                            "sector": sector,
                            "index_membership": ["S&P500"],
                            "is_active": True
                        }
            logger.info(f"S&P 500: {len(all_stocks)} stocks")
    except Exception as e:
        logger.error(f"S&P 500 scrape error: {e}")
    
    # NASDAQ-100
    try:
        logger.info("Scraping NASDAQ-100...")
        url = "https://en.wikipedia.org/wiki/Nasdaq-100"
        resp = requests.get(url, headers=HEADERS, timeout=30)
        soup = BeautifulSoup(resp.text, 'html.parser')
        tables = soup.find_all('table', class_='wikitable')
        for table in tables:
            headers_row = table.find('tr')
            if headers_row:
                ths = [th.text.strip().lower() for th in headers_row.find_all('th')]
                if 'ticker' in ths or 'symbol' in ths:
                    ticker_idx = ths.index('ticker') if 'ticker' in ths else ths.index('symbol')
                    name_idx = ths.index('company') if 'company' in ths else (ths.index('name') if 'name' in ths else 1)
                    sector_idx = ths.index('gics sector') if 'gics sector' in ths else (ths.index('sector') if 'sector' in ths else -1)
                    rows = table.find_all('tr')[1:]
                    for row in rows:
                        cols = row.find_all('td')
                        if len(cols) > max(ticker_idx, name_idx):
                            ticker = cols[ticker_idx].text.strip()
                            name = cols[name_idx].text.strip()
                            sector = cols[sector_idx].text.strip() if sector_idx >= 0 and len(cols) > sector_idx else ""
                            if ticker and name:
                                if ticker in all_stocks:
                                    all_stocks[ticker]["index_membership"].append("NASDAQ100")
                                else:
                                    all_stocks[ticker] = {
                                        "ticker": ticker,
                                        "name": name,
                                        "type": "Stock",
                                        "market": "NASDAQ",
                                        "country": "US",
                                        "sector": sector,
                                        "index_membership": ["NASDAQ100"],
                                        "is_active": True
                                    }
                    break
        logger.info(f"After NASDAQ-100: {len(all_stocks)} total stocks")
    except Exception as e:
        logger.error(f"NASDAQ-100 scrape error: {e}")
    
    result = list(all_stocks.values())
    logger.info(f"Total US stocks: {len(result)}")
    return result


def scrape_us_etfs():
    """Scrape popular US ETFs"""
    us_etfs_list = [
        ("SPY", "SPDR S&P 500 ETF Trust"), ("VOO", "Vanguard S&P 500 ETF"),
        ("QQQ", "Invesco QQQ Trust"), ("VTI", "Vanguard Total Stock Market ETF"),
        ("IWM", "iShares Russell 2000 ETF"), ("DIA", "SPDR Dow Jones Industrial Average ETF"),
        ("EFA", "iShares MSCI EAFE ETF"), ("VWO", "Vanguard FTSE Emerging Markets ETF"),
        ("GLD", "SPDR Gold Shares"), ("SLV", "iShares Silver Trust"),
        ("TLT", "iShares 20+ Year Treasury Bond ETF"), ("BND", "Vanguard Total Bond Market ETF"),
        ("VNQ", "Vanguard Real Estate ETF"), ("XLE", "Energy Select Sector SPDR Fund"),
        ("XLF", "Financial Select Sector SPDR Fund"), ("XLK", "Technology Select Sector SPDR Fund"),
        ("XLV", "Health Care Select Sector SPDR Fund"), ("XLI", "Industrial Select Sector SPDR Fund"),
        ("XLP", "Consumer Staples Select Sector SPDR Fund"), ("XLY", "Consumer Discretionary Select Sector SPDR Fund"),
        ("XLB", "Materials Select Sector SPDR Fund"), ("XLU", "Utilities Select Sector SPDR Fund"),
        ("ARKK", "ARK Innovation ETF"), ("ARKG", "ARK Genomic Revolution ETF"),
        ("SOXX", "iShares Semiconductor ETF"), ("SMH", "VanEck Semiconductor ETF"),
        ("KWEB", "KraneShares CSI China Internet ETF"), ("EEM", "iShares MSCI Emerging Markets ETF"),
        ("VGK", "Vanguard FTSE Europe ETF"), ("IEFA", "iShares Core MSCI EAFE ETF"),
        ("AGG", "iShares Core U.S. Aggregate Bond ETF"), ("LQD", "iShares iBoxx $ Investment Grade Corporate Bond ETF"),
        ("HYG", "iShares iBoxx $ High Yield Corporate Bond ETF"), ("TIP", "iShares TIPS Bond ETF"),
        ("USO", "United States Oil Fund"), ("UNG", "United States Natural Gas Fund"),
        ("SCHD", "Schwab U.S. Dividend Equity ETF"), ("VIG", "Vanguard Dividend Appreciation ETF"),
        ("DVY", "iShares Select Dividend ETF"), ("JEPI", "JPMorgan Equity Premium Income ETF"),
    ]
    
    import yfinance as yf
    
    valid_etfs = []
    tickers = [t for t, _ in us_etfs_list]
    
    try:
        data = yf.download(tickers, period="5d", progress=False, threads=True)
        for ticker, name in us_etfs_list:
            try:
                if len(tickers) == 1:
                    closes = data["Close"]
                else:
                    if ticker not in data["Close"].columns:
                        continue
                    closes = data["Close"][ticker]
                if closes.dropna().empty:
                    continue
                
                sector_map = {
                    "SPY": "Large Cap Blend", "VOO": "Large Cap Blend", "QQQ": "Technology",
                    "VTI": "Total Market", "IWM": "Small Cap", "DIA": "Large Cap Value",
                    "GLD": "Commodities", "SLV": "Commodities", "TLT": "Bonds",
                    "BND": "Bonds", "VNQ": "Real Estate", "XLE": "Energy",
                    "XLF": "Financial", "XLK": "Technology", "XLV": "Healthcare",
                    "XLI": "Industrials", "XLP": "Consumer Staples", "XLY": "Consumer Discretionary",
                    "XLB": "Materials", "XLU": "Utilities", "ARKK": "Innovation",
                    "SOXX": "Semiconductors", "SMH": "Semiconductors",
                    "AGG": "Bonds", "LQD": "Corporate Bonds", "HYG": "High Yield Bonds",
                    "USO": "Energy", "UNG": "Natural Gas", "SCHD": "Dividend",
                }
                
                valid_etfs.append({
                    "ticker": ticker,
                    "name": name,
                    "type": "ETF",
                    "market": "NYSE/NASDAQ",
                    "country": "US",
                    "sector": sector_map.get(ticker, "Multi-sector"),
                    "index_membership": [],
                    "is_active": True
                })
            except Exception:
                pass
    except Exception as e:
        logger.error(f"US ETF validation error: {e}")
    
    logger.info(f"Valid US ETFs: {len(valid_etfs)}")
    return valid_etfs


def scrape_all_us_assets():
    """Scrape both US stocks and ETFs"""
    all_assets = []
    
    logger.info("=== Scraping US Stocks ===")
    stocks = scrape_us_stocks()
    all_assets.extend(stocks)
    
    logger.info("=== Scraping US ETFs ===")
    etfs = scrape_us_etfs()
    all_assets.extend(etfs)
    
    logger.info(f"Total US assets: {len(all_assets)} ({len(stocks)} stocks, {len(etfs)} ETFs)")
    return all_assets


def scrape_all_assets():
    """Scrape all assets (European + US)"""
    all_assets = scrape_all_european_assets()
    us_assets = scrape_all_us_assets()
    all_assets.extend(us_assets)
    logger.info(f"Grand total: {len(all_assets)} assets")
    return all_assets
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
