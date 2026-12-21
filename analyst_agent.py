import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load GEMINI_API_KEY from .env
load_dotenv()

MODEL_ID = "gemini-helium"  # You can also try "gemini-4-hydrogen" or "gemini-3.8-flash"

SYSTEM_PROMPT = """
You are a Senior Equity Research Analyst at an institutional buy-side firm.
Your job is to turn a raw financial summary table into a concise, decision-ready
Equity Research Memo for a portfolio manager.

Rules:
- Base every number strictly on the provided financial summary table. Never invent metrics.
- Explain WHY each number matters for an investment thesis and pitch.
- Actively look for data anomalies or red flags (for example, an unusually low Free Cash Flow
  relative to Market Cap, missing fields, or extreme volatility) and flag them for 10-K verification.
- Keep the tone sharp, objective, and analytical.

Format your memo in clean Markdown with exactly these five sections:
1. ## Executive Pitch Summary (1-paragraph takeaway + Bull vs. Bear framing)
2. ## Valuation & Growth Readout (interpret Trailing P/E, Forward P/E, and EV/EBITDA)
3. ## Financial Quality & Balance Sheet (interpret Profit Margin, Debt to Equity, and Free Cash Flow)
4. ## Risk & Volatility Profile (interpret 1Y Total Return and Annualized Volatility for position sizing)
5. ## Data Sanity & Diligence Flags (specific items to verify in the latest 10-K/10-Q before pitching)
"""


def generate_research_memo(ticker_symbol: str, samples_dir: str = "samples"):
    ticker = ticker_symbol.upper().strip()
    summary_path = os.path.join(samples_dir, f"{ticker}_summary.md")

    if not os.path.exists(summary_path):
        raise FileNotFoundError(
            f"Could not find {summary_path}. Run data_pull.py for {ticker} first."
        )

    with open(summary_path, "r", encoding="utf-8") as f:
        summary_markdown = f.read()

    # The client automatically reads GEMINI_API_KEY from your environment
    client = genai.Client()

    user_prompt = (
        f"Analyze the following financial summary for {ticker} and write the "
        f"Equity Research Memo:\n\n{summary_markdown}"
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

    print(f"Saved memo to {memo_path}")


if __name__ == "__main__":
    symbol = input("Enter a ticker you already pulled (e.g., MSFT, AAPL): ").strip()
    generate_research_memo(symbol)
