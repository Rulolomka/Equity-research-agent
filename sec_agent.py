import os
from dotenv import load_dotenv
from edgar import Company, set_identity

load_dotenv()

identity = os.getenv("EDGAR_IDENTITY")
if not identity:
    raise ValueError("EDGAR_IDENTITY not found in .env file.")

set_identity(identity)


def statement_to_markdown(statement) -> str:
    """Convert an EdgarTools financial statement to a clean Markdown table."""
    if statement is None:
        return "_Statement not available._"
    try:
        return statement.render().to_markdown()
    except Exception:
        return statement.to_dataframe(view="standard").to_markdown(index=False)


def fetch_latest_10k(ticker_symbol: str, output_dir: str = "samples") -> str:
    ticker = ticker_symbol.upper().strip()
    os.makedirs(output_dir, exist_ok=True)

    company = Company(ticker)
    filing = company.get_filings(form="10-K").latest()
    tenk = filing.obj()

    # Pull structured multi-year XBRL statements
    financials = company.get_financials()
    income_md = statement_to_markdown(financials.income_statement())
    balance_md = statement_to_markdown(financials.balance_sheet())
    cashflow_md = statement_to_markdown(financials.cash_flow_statement())

    # Pull narrative sections (trimmed to stay focused and fast)
    risk_factors = str(tenk.risk_factors or "Not available")[:8000]
    mda = str(tenk.management_discussion or "Not available")[:10000]

    out_path = os.path.join(output_dir, f"{ticker}_10k_extract.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# Latest 10-K Financial & Narrative Extract: {company.name} ({ticker})\n")
        f.write(f"**Filing Date:** {filing.filing_date}\n\n")

        f.write("## Consolidated Income Statement (SEC XBRL)\n\n")
        f.write(income_md + "\n\n")

        f.write("## Consolidated Balance Sheet (SEC XBRL)\n\n")
        f.write(balance_md + "\n\n")

        f.write("## Consolidated Statement of Cash Flows (SEC XBRL)\n\n")
        f.write(cashflow_md + "\n\n")

        f.write("## Item 1A: Risk Factors (Excerpt)\n\n")
        f.write(risk_factors + "\n\n")

        f.write("## Item 7: Management's Discussion & Analysis (Excerpt)\n\n")
        f.write(mda + "\n")

    print(f"Saved structured 10-K extract to {out_path}")
    return out_path


if __name__ == "__main__":
    symbol = input("Enter a US stock ticker for 10-K extraction (e.g., AAPL, MSFT): ").strip()
    fetch_latest_10k(symbol)

