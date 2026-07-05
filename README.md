# SEC Filing Contrast & Risk-Shift Detector ⚖️

An AI-powered forensic financial auditing platform that parses, aligns, and audits changes in **Item 1A (Risk Factors)** of a public company's two most recent annual reports (10-K filings). It uses Gemini's advanced reasoning capabilities and structured schemas to highlight how corporate management is shifting disclosures—identifying newly added risks, escalated warning levels, or omitted risk factors.

---

## 🚀 Key Features

- **SEC Edgar Crawler & Ticker Resolver**: Queries EDGAR directories, resolves ticker symbols to padded 10-digit CIK numbers, and downloads raw submissions.
- **Item 1A Extraction Engine**: Cleanly strips nested HTML components and uses length-based heuristics to isolate risk factors while bypassing Table of Contents lists.
- **Paragraph Alignment Diffing**: Employs `difflib.SequenceMatcher` sliding window comparisons to identify added, deleted, and reworded paragraphs.
- **Pydantic Structured AI Auditor**: Batches paragraph modifications and prompts Gemini using Pydantic schema validation to guarantee structured JSON output detailing categories, severities, and investor implications.
- **Interactive Plotly Dashboard**: Renders visual card statistics, risk severity pie charts, category frequency charts, and expanding side-by-side wording diff highlights.
- **Pre-cached Sample Library**: Includes offline datasets for Apple (`AAPL`) and Tesla (`TSLA`) to allow instant demonstration without hitting SEC request limits.
- **Comprehensive Unit Testing**: Includes unit tests verifying scraper mappings, diff trackers, and document parsing boundaries.

---

## 🛠️ Tech Stack

- **Core**: Python 3.10+
- **Frontend & Visuals**: Streamlit, Plotly, Pandas
- **AI Engine**: Google GenAI SDK (Gemini 2.5/2.0)
- **Scraping & Cleaners**: Requests, BeautifulSoup4
- **Utilities**: Pydantic, Python-dotenv

---

## 📦 Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone <your-repository-url>
   cd SEC-Filing-Risk-Detector
   ```

2. **Create and Activate a Virtual Environment**:
   * **Windows**:
     ```bash
     python -m venv venv
     .\venv\Scripts\activate
     ```
   * **macOS/Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**:
   Create a `.env` file in the root folder and add your credentials:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   SEC_USER_EMAIL=your_email@example.com
   ```
   *(Note: The SEC EDGAR API requires a User-Agent containing a name and valid contact email, or connections will return a 403 Forbidden error).*

5. **Start the Application**:
   ```bash
   streamlit run app.py
   ```
   The dashboard will be available at `http://localhost:8501`.

---

## 🧪 Running Tests

A unit testing suite is provided under the `tests/` directory to verify extraction pipelines, CIK resolvers, and comparative matching engines.

Execute the tests inside the activated environment:
```bash
python -m unittest tests/test_sec_tools.py
```

---

## 🕵️ Example Analysis Pipeline
1. Input a ticker symbol (e.g., `AAPL`) or choose one of the pre-cached samples.
2. The engine fetches the submissions index, locating the accession files of the two most recent 10-Ks.
3. The raw HTML documents are parsed, cleaning table cells and extracting Item 1A Risk Factors.
4. Paragraph diffing is calculated, sending changed sections to Gemini.
5. A structured JSON audit report is generated, analyzing language changes (e.g. shifting from hypothetical *"we could face"* to active warnings *"we are experiencing"*).
6. Plotly renders categorical risk profiles and severity metrics.
