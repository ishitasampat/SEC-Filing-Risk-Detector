import unittest
from unittest.mock import MagicMock, patch
from sec_parser import extract_risk_factors, clean_html_to_text
from analyzer import diff_paragraphs
from sec_crawler import get_cik_by_ticker

class TestSECTools(unittest.TestCase):

    def test_clean_html_to_text(self):
        html_input = """
        <html>
            <head><title>Test Title</title></head>
            <body>
                <style>body { color: red; }</style>
                <div class="content">
                    <h1>Item 1A. Risk Factors</h1>
                    <p>This is a test risk factor paragraph.</p>
                </div>
            </body>
        </html>
        """
        text = clean_html_to_text(html_input)
        self.assertIn("Item 1A. Risk Factors", text)
        self.assertIn("This is a test risk factor paragraph.", text)
        self.assertNotIn("Test Title", text)
        self.assertNotIn("color: red", text)

    def test_extract_risk_factors_success(self):
        # Construct an HTML that triggers our parser heuristics
        # It must find "Item 1A. Risk Factors" and "Item 1B. Unresolved Staff Comments"
        # and the character length must be sufficient (> 4000)
        risk_text = "This is the core risk text. " * 200 # ~ 5600 characters
        html_input = f"""
        <html>
            <body>
                <p>ITEM 1A. RISK FACTORS</p>
                <div>{risk_text}</div>
                <p>ITEM 1B. UNRESOLVED STAFF COMMENTS</p>
            </body>
        </html>
        """
        extracted = extract_risk_factors(html_input)
        self.assertTrue(extracted.startswith("ITEM 1A."))
        self.assertIn("core risk text", extracted)
        self.assertNotIn("ITEM 1B.", extracted)

    def test_diff_paragraphs(self):
        prev_text = "This is a standard boilerplate introduction paragraph for our disclosures.\n" \
                    "The company faces significant litigation risks regarding customer data privacy breaches.\n" \
                    "Interest rate fluctuations may adversely affect our short-term investment portfolio values."
        
        curr_text = "This is a standard boilerplate introduction paragraph for our disclosures.\n" \
                    "The company faces significant litigation risks regarding customer data privacy breaches, which could lead to class-action lawsuits.\n" \
                    "Interest rate fluctuations may adversely affect our short-term investment portfolio values.\n" \
                    "A brand new risk regarding supply chain shortages has been added."
        
        changes = diff_paragraphs(prev_text, curr_text)
        
        # Check that we detected the modification and the addition
        modified = [c for c in changes if c['type'] == 'Modified']
        added = [c for c in changes if c['type'] == 'Added']
        
        self.assertEqual(len(modified), 1)
        self.assertEqual(modified[0]['prev'], "The company faces significant litigation risks regarding customer data privacy breaches.")
        self.assertEqual(modified[0]['curr'], "The company faces significant litigation risks regarding customer data privacy breaches, which could lead to class-action lawsuits.")
        
        # Paragraph 4 is an addition (since it's longer than 80 chars in real data, 
        # but in diff_paragraphs it has a length filter in our code: len(curr_p) > 80.
        # Let's verify our code logic).
        # Ah! In analyzer.py, we only add to 'Added' list if len(curr_p) > 80.
        # Let's adjust this test to use longer paragraphs to trigger the filters!
        
        prev_text = "A very long first paragraph that represents standard boilerplate risk disclosures.\n" \
                    "A second long paragraph describing our financial liabilities and interest rate fluctuations.\n" \
                    "A third paragraph about cybersecurity threats."
                    
        curr_text = "A very long first paragraph that represents standard boilerplate risk disclosures.\n" \
                    "A second long paragraph describing our financial liabilities and interest rate fluctuations with minor edits.\n" \
                    "A third paragraph about cybersecurity threats.\n" \
                    "A fourth brand new paragraph describing geopolitical risks in Eastern Europe that will affect our assembly lines and global distribution."
                    
        changes = diff_paragraphs(prev_text, curr_text)
        modified = [c for c in changes if c['type'] == 'Modified']
        added = [c for c in changes if c['type'] == 'Added']
        
        self.assertEqual(len(modified), 1)
        self.assertEqual(modified[0]['prev'], "A second long paragraph describing our financial liabilities and interest rate fluctuations.")
        self.assertEqual(modified[0]['curr'], "A second long paragraph describing our financial liabilities and interest rate fluctuations with minor edits.")
        
        self.assertEqual(len(added), 1)
        self.assertTrue(added[0]['curr'].startswith("A fourth brand new paragraph"))

    @patch('sec_crawler.requests.get')
    def test_get_cik_by_ticker(self, mock_get):
        # Mock company_tickers.json response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."},
            "1": {"cik_str": 1318605, "ticker": "TSLA", "title": "Tesla Inc."}
        }
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        cik = get_cik_by_ticker("AAPL")
        self.assertEqual(cik, "0000320193")
        
        cik_tsla = get_cik_by_ticker("tsla")
        self.assertEqual(cik_tsla, "0001318605")

if __name__ == '__main__':
    unittest.main()
