import re
from bs4 import BeautifulSoup

def clean_html_to_text(html_content):
    """
    Strips HTML structure using BeautifulSoup, extracts content, and normalizes whitespaces.
    """
    # Use lxml parser for fast parsing
    try:
        soup = BeautifulSoup(html_content, "html.parser")
    except Exception:
        soup = BeautifulSoup(html_content, "html.parser")
        
    # Remove style, script, head, link, and metadata elements
    for element in soup(["script", "style", "head", "title", "meta", "noscript"]):
        element.decompose()
        
    text = soup.get_text(separator="\n")
    
    # Standardize whitespace and remove empty lines
    lines = []
    for line in text.splitlines():
        cleaned = line.strip()
        # Remove empty lines and lines that look like page dividers (e.g. just underscores/dashes)
        if cleaned and not re.match(r'^[-_=\*\s\.]+$', cleaned):
            # Clean non-breaking space characters and odd symbols
            cleaned = cleaned.replace('\xa0', ' ').replace('\u200b', '')
            lines.append(cleaned)
            
    return "\n".join(lines)

def extract_risk_factors(html_content):
    """
    Locates and extracts the 'Item 1A. Risk Factors' section from raw 10-K HTML.
    Bypasses Table of Contents matches using length heuristics.
    """
    text = clean_html_to_text(html_content)
    
    # Case-insensitive patterns for starts & ends
    item_1a_patterns = [
        re.compile(r'\bITEM\s+1A\.?\s+RISK\s+FACTORS\b', re.IGNORECASE),
        re.compile(r'\bITEM\s+1A\.?\b', re.IGNORECASE)
    ]
    
    item_1b_patterns = [
        re.compile(r'\bITEM\s+1B\.?\s+UNRESOLVED\s+STAFF\s+COMMENTS\b', re.IGNORECASE),
        re.compile(r'\bITEM\s+2\.?\s+PROPERTIES\b', re.IGNORECASE),
        re.compile(r'\bITEM\s+2\.?\b', re.IGNORECASE),
        re.compile(r'\bITEM\s+3\.?\b', re.IGNORECASE)
    ]
    
    starts = []
    for pat in item_1a_patterns:
        for match in pat.finditer(text):
            starts.append(match.start())
            
    ends = []
    for pat in item_1b_patterns:
        for match in pat.finditer(text):
            ends.append(match.start())
            
    starts.sort()
    ends.sort()
    
    best_start = -1
    best_end = -1
    max_len = 0
    
    # Heuristics:
    # - Risk factors text length should be between 4,000 and 300,000 characters.
    # - Short ranges are typically Table of Contents links and should be ignored.
    for s in starts:
        for e in ends:
            if e > s:
                length = e - s
                if 4000 < length < 300000:
                    if length > max_len:
                        max_len = length
                        best_start = s
                        best_end = e
                        
    if best_start != -1 and best_end != -1:
        return text[best_start:best_end].strip()
        
    # Fallback: if heuristics fail, pick first start occurrence past TOC (usually >25,000 characters in)
    # and take a reasonable chunk of text.
    if starts:
        valid_starts = [s for s in starts if s > 25000]
        start_idx = valid_starts[0] if valid_starts else starts[-1]
        
        # Grab next 60k characters as a fallback
        return text[start_idx:start_idx+60000].strip() + "\n\n... [Risk Factors section boundary limit reached or truncated] ..."
        
    return "Error: Could not extract Item 1A. Risk Factors from this filing document HTML."
