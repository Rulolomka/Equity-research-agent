# Multi-Agent Equity Research Memo Tool

An automated Python research pipeline that combines live market data, official SEC Form 10-K filings, multi-year fundamental ratio analysis, relative performance versus the S&P 500, and LLM synthesis to produce institutional-style equity research memos and visual summaries.

## Featured Company: Merit Medical Systems (MMSI)

Merit Medical Systems is a mid-cap interventional and diagnostic medical-device company. The samples below are the full pipeline output for MMSI, including a relative-performance comparison against the S&P 500 and med-tech peers BSX, BDX, and TFX.

## Sample Output (Zero-Click Preview)

* **Full Buy-Side Memo:** [Merit Medical Systems (MMSI) — Equity Research Memo](samples/MMSI_memo.md)
* **Market Data & Formula Sheet:** [MMSI Financial Summary](samples/MMSI_summary.md)
* **Structured SEC Filing Extract:** [MMSI Form 10-K Extract (XBRL Statements, Risk Factors & MD&A)](samples/MMSI_10k_extract.md)
* **Fundamental Ratio Scorecard:** [MMSI Fundamental Ratio & Trend Analysis](samples/MMSI_fundamentals.md)
* **Relative Performance & Risk:** [MMSI vs. S&P 500, BSX, BDX, and TFX](samples/MMSI_relative_perf.md)

![MMSI 1-Year Closing Price](samples/MMSI_price_chart.png)

![MMSI Relative Performance vs. S&P 500 and Peers](samples/MMSI_relative_perf.png)

### Additional Samples

* **Apple (AAPL):** [Memo](samples/AAPL_memo.md) · [Summary](samples/AAPL_summary.md) · [10-K Extract](samples/AAPL_10k_extract.md) · [Fundamentals](samples/AAPL_fundamentals.md) · [Relative Performance](samples/AAPL_relative_perf.md)
* **Microsoft (MSFT):** [Financial Summary](samples/MSFT_summary.md)

---

## System Architecture

The pipeline separates deterministic financial data retrieval from LLM reasoning to minimize hallucinations and flag third-party data anomalies:

1. **Market Data Agent (`data_pull.py`):** Pulls live pricing, valuation multiples (Trailing/Forward P/E, EV/EBITDA), balance sheet/cash flow ratios (Debt-to-Equity, Free Cash Flow), and 1-year price history via `yfinance`. Computes 1Y total return, daily volatility, and annualized volatility ($\sigma \times \sqrt{252}$), outputting a Markdown table and price chart.
2. **SEC Filings Agent (`sec_agent.py`):** Connects directly to SEC EDGAR via `edgartools` to pull the latest Form 10-K, converting official XBRL Income Statement, Balance Sheet, and Cash Flow tables into Markdown alongside Item 1A (Risk Factors) and Item 7 (MD&A).
3. **Fundamentals Agent (`fundamentals_agent.py`):** Pulls the last three Form 10-K filings from SEC EDGAR and computes a multi-year scorecard for liquidity (Current, Quick, and Cash ratios), leverage and solvency (Debt to Equity, Current Liabilities to Inventory, Total Liabilities to Net Worth), efficiency (Collection Period, Inventory Turnover, Sales to Assets, Sales to Net Working Capital), and profitability (Gross Profit Margin, ROA, ROE). It flags each ratio as improving or deteriorating, then uses the Gemini API to judge whether the company is fundamentally getting better or worse and writes the result to `samples/{TICKER}_fundamentals.md`.
4. **Relative Performance Agent (`relative_perf.py`):** Compares the target stock with the S&P 500 and optional peers. It reports total return, excess return versus the S&P 500, 1-year daily beta, annualized volatility, Sharpe ratio, maximum drawdown, and correlation with the S&P 500, then saves a rebased performance chart and drawdown chart to `samples/{TICKER}_relative_perf.md` and `samples/{TICKER}_relative_perf.png`.
5. **Lead Analyst Agent (`analyst_agent.py`):** Uses the Gemini API (`google-genai`) at low temperature (`0.3`) to cross-check Yahoo Finance metrics against the official SEC 10-K, highlight data discrepancies, and draft a structured 6-section investment memo.
6. **Orchestrator (`main.py`):** Runs the market-data, SEC, fundamentals, and analyst agents end-to-end from a single ticker input. Run `relative_perf.py` separately to add the peer comparison and drawdown chart.

---

## Quick Start

```bash
# 1. Clone the repository and activate a virtual environment
git clone https://github.com/yaroslavsumtsov/Equity-research-agent.git
cd Equity-research-agent
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables in a local .env file
# GEMINI_API_KEY="your_google_ai_studio_key"
# EDGAR_IDENTITY="Your Name your.email@example.com"

# 4. Run the full multi-agent pipeline
python3 main.py

# 5. Optional: compare the stock with the S&P 500 and peers
python3 relative_perf.py
```
