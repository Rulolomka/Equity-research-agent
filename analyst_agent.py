import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL_ID = "gemini-helium"  # Fallback options: "gemini-4-hydrogen" or "gemini-3.8-flash"

SYSTEM_PROMPT = """
You are a Senior Equity Research Analyst at an institutional buy-side firm.
You are given TWO sources for a company:
1. A Market Data Summary (live price, valuation multiples, 1Y return, volatility from Yahoo Finance).
2. An official SEC Form 10-K Extract (structured Income Statement, Balance Sheet, Cash Flow Statement,
   Item 1A Risk Factors, and Item 7 MD&A).

Rules:
- Base every number strictly on the provided documents. Never invent metrics.
- Whenever Yahoo Finance numbers conflict with the SEC 10-K (for example, Free Cash Flow or Debt),
  trust the SEC 10-K and explicitly note the discrepancy.
- Convert any flattened financial figures from MD&A (such as segment revenue and gross margin %)
  into clean, easy-to-read Markdown tables.
- Keep the tone sharp, objective, and pitch-ready.

Format your memo in clean Markdown with exactly these six sections:
1. ## Executive Pitch Summary (1-paragraph thesis + Bull vs. Bear bullets)
2. ## Revenue, Segment & Gross Margin Breakdown (clean Markdown table from the 10-K showing multi-year trends + brief takeaway)
3. ## Valuation & Market Readout (interpret Trailing P/E, Forward P/E, EV/EBITDA, and Market Cap)
4. ## Financial Quality, Cash Flow & Balance Sheet (cross-check 10-K Income/Cash Flow/Balance Sheet with Profit Margin, Debt to Equity, and FCF)
5. ## Key 10-K Risks & Volatility Profile (cite specific risks from Item 1A alongside 1Y Return and Annualized Volatility)
6. ## Data Sanity & Diligence Flags (any Yahoo vs. SEC 10-K discrepancies or items to verify before pitching)
"""


def generate_research_memo(ticker_symbol: str, samples_dir: str = "samples") -> str:
    ticker = ticker_symbol.upper().strip()
    summary_path = os.path.join(samples_dir, f"{ticker}_summary.md")
    tenk_path = os.path.join(samples_dir, f"{ticker}_10k_extract.md")

    if not os.path.exists(summary_path):
        raise FileNotFoundError(f"Missing {summary_path}. Run data_pull.py first.")

    with open(summary_path, "r", encoding="utf-8") as f:
        summary_markdown = f.read()

    if os.path.exists(tenk_path):
        with open(tenk_path, "r", encoding="utf-8") as f:
            tenk_markdown = f.read()
    else:
        tenk_markdown = "No SEC 10-K extract was provided."

    client = genai.Client()

    user_prompt = (
        f"Write an institutional Equity Research Memo for {ticker} using both sources below.\n\n"
        f"=== SOURCE 1: MARKET DATA SUMMARY ===\n{summary_markdown}\n\n"
        f"=== SOURCE 2: SEC FORM 10-K EXTRACT ===\n{tenk_markdown}"
    )

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,
        ),
    )

    memo_path = os.path.join(samples_dir, f"{ticker}_memo.md")
    with open(memo_path, "w", encoding="utf-8") as f:
        f.write(f"# Equity Research Memo: {ticker}\n\n")
        f.write(response.text)

    print(f"Saved combined research memo to {memo_path}")
    return memo_path


if __name__ == "__main__":
    symbol = input("Enter a ticker to analyze (e.g., AAPL, MSFT): ").strip()
    generate_research_memo(symbol)

