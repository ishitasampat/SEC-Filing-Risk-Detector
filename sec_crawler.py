import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()

SEC_TICKER_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL_TPL = "https://data.sec.gov/submissions/CIK{cik}.json"
ARCHIVE_URL_TPL = "https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{doc}"

# Headers required by the SEC. User-Agent must have Name & Email.
EMAIL = os.getenv("SEC_USER_EMAIL", "developer@example.com")
HEADERS = {
    "User-Agent": f"FintechRiskAnalyzer {EMAIL}"
}

def get_cik_by_ticker(ticker):
    """
    Looks up the CIK (Central Index Key) for a given ticker symbol.
    Returns the padded 10-digit CIK string.
    """
    ticker = ticker.strip().upper()
    try:
        response = requests.get(SEC_TICKER_URL, headers=HEADERS, timeout=10)
        response.raise_for_status()
        ticker_data = response.json()
        
        for item in ticker_data.values():
            if item['ticker'] == ticker:
                # CIK must be padded to 10 digits
                return str(item['cik_str']).zfill(10)
                
        # Fallback search inside title or values
        for item in ticker_data.values():
            if str(item.get('ticker', '')).upper() == ticker:
                return str(item['cik_str']).zfill(10)
    except Exception as e:
        raise ValueError(f"Failed to fetch CIK list from SEC: {e}")
        
    raise ValueError(f"Ticker '{ticker}' not found in SEC database.")

def fetch_recent_10k_links(cik):
    """
    Fetches the metadata for the most recent submissions of a CIK
    and returns a list of dictionaries containing accession numbers, document names, and filing dates
    for the two most recent 10-K filings.
    """
    url = SUBMISSIONS_URL_TPL.format(cik=cik)
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        recent_filings = data.get('filings', {}).get('recent', {})
        if not recent_filings:
            raise ValueError("No recent filings found for this CIK.")
            
        filing_list = []
        for idx in range(len(recent_filings.get('accessionNumber', []))):
            form = recent_filings['form'][idx]
            if form == '10-K':
                accession = recent_filings['accessionNumber'][idx]
                primary_doc = recent_filings['primaryDocument'][idx]
                filing_date = recent_filings['filingDate'][idx]
                report_date = recent_filings.get('reportDate', recent_filings['filingDate'])[idx]
                
                # Format accession number: remove dashes for download URL
                accession_clean = accession.replace('-', '')
                
                filing_list.append({
                    "accession_raw": accession,
                    "accession_clean": accession_clean,
                    "primary_doc": primary_doc,
                    "filing_date": filing_date,
                    "report_date": report_date,
                    "year": report_date.split('-')[0]
                })
                
                # We only need the two most recent 10-Ks
                if len(filing_list) == 2:
                    break
                    
        if len(filing_list) < 2:
            # Try to fetch additional pages of filings if the recent block is too short
            # (In practice, 10-Ks are always listed in the first block since they are recent/historical combined)
            pass
            
        return filing_list
    except Exception as e:
        raise ValueError(f"Failed to fetch submission metadata from SEC EDGAR: {e}")

def download_filing_html(cik, accession_clean, primary_doc):
    """
    Downloads the raw HTML content of a specific 10-K document from SEC EDGAR.
    """
    url = ARCHIVE_URL_TPL.format(cik=cik, accession=accession_clean, doc=primary_doc)
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        raise ValueError(f"Failed to download filing document from {url}: {e}")

def get_recent_10k_filings(ticker):
    """
    Orchestrator: Takes a ticker symbol and downloads the raw HTML for the two most recent 10-K filings.
    Returns: A list of dicts: [{'html': html_str, 'year': year, 'date': date}, ...]
    """
    cik = get_cik_by_ticker(ticker)
    links = fetch_recent_10k_links(cik)
    
    if len(links) < 2:
        raise ValueError(f"Found only {len(links)} 10-K filing(s). Need at least 2 historical 10-Ks to run a comparison.")
        
    results = []
    for link in links:
        html_content = download_filing_html(cik, link['accession_clean'], link['primary_doc'])
        results.append({
            "ticker": ticker,
            "cik": cik,
            "html": html_content,
            "year": link['year'],
            "filing_date": link['filing_date'],
            "report_date": link['report_date']
        })
        
    return results
