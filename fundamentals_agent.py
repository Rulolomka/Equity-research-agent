import os
import pandas as pd
from dotenv import load_dotenv
from edgar import Company, set_identity
from edgar.xbrl import XBRLS
from google import genai
from google.genai import types

load_dotenv()

identity = os.getenv("EDGAR_IDENTITY")
if not identity:
    raise ValueError("EDGAR_IDENTITY not found in .env file.")
set_identity(identity)

MODEL_ID = "gemini-helium"  # Fallback: "gemini-4-hydrogen" or "gemini-3.8-flash"

# Ratio ruleset: (Category, Name, Unit, Good Direction)
RATIO_RULES = [
    ("Liquidity", "Current Ratio", "x", "rising"),
    ("Liquidity", "Quick Ratio", "x", "rising"),
    ("Liquidity", "Cash Ratio", "x", "rising"),
    ("Leverage & Solvency", "Debt to Equity", "x", "falling"),
    ("Leverage & Solvency", "Current Liabilities to Inventory", "x", "falling"),
    ("Leverage & Solvency", "Total Liabilities to Net Worth", "x", "falling"),
    ("Efficiency & Activity", "Collection Period (DSO)", "days", "falling"),
    ("Efficiency & Activity", "Inventory Turnover", "x", "rising"),
    ("Efficiency & Activity", "Sales to Assets", "x", "rising"),
    ("Efficiency & Activity", "Sales to Net Working Capital", "x", "rising"),
    ("Profitability & Return", "Gross Profit Margin", "%", "rising"),
    ("Profitability & Return", "Return on Assets (ROA)", "%", "rising"),
    ("Profitability & Return", "Return on Equity (ROE)", "%", "rising"),
]


def clean_statement_df(df: pd.DataFrame) -> pd.DataFrame:
    """Remove abstract header rows and dimensional breakdowns."""
    out = df.copy()
    if "abstract" in out.columns:
        out = out[out["abstract"] != True]
    if "dimension" in out.columns:
        out = out[out["dimension"] != True]
    return out


def get_period_cols(df: pd.DataFrame, max_years: int = 3) -> list[str]:
    """Return fiscal year-end date columns sorted oldest to newest."""
    cols = [c for c in df.columns if isinstance(c, str) and c[:4].isdigit() and "-" in c]
    cols = sorted(cols)[-max_years:]
    return cols


def extract_series(
    df: pd.DataFrame,
    periods: list[str],
    concept_candidates: list[str],
    label_keywords: list[str],
) -> dict[str, float | None]:
    """Extract a multi-year numeric series by XBRL concept first, then label fallback."""
    # 1. Try exact/partial match on standard_concept or concept
    for col_name in ("standard_concept", "concept"):
        if col_name in df.columns:
            series_col = df[col_name].astype(str)
            for candidate in concept_candidates:
                matches = df[series_col.str.contains(candidate, case=False, na=False)]
                for _, row in matches.iterrows():
                    vals = {p: pd.to_numeric(row.get(p), errors="coerce") for p in periods}
                    if any(pd.notna(v) for v in vals.values()):
                        return {p: (float(v) if pd.notna(v) else None) for p, v in vals.items()}

    # 2. Fallback to label keywords
    if "label" in df.columns:
        label_col = df["label"].astype(str)
        for kw in label_keywords:
            matches = df[label_col.str.contains(kw, case=False, na=False)]
            for _, row in matches.iterrows():
                vals = {p: pd.to_numeric(row.get(p), errors="coerce") for p in periods}
                if any(pd.notna(v) for v in vals.values()):
                    return {p: (float(v) if pd.notna(v) else None) for p, v in vals.items()}

    return {p: None for p in periods}


def safe_div(num: float | None, den: float | None) -> float | None:
    if num is None or den is None or den == 0:
        return None
    return num / den


def format_val(val: float | None, unit: str) -> str:
    if val is None:
        return "N/A"
    if unit == "%":
        return f"{val * 100:.2f}%"
    if unit == "days":
        return f"{val:.1f}d"
    return f"{val:.2f}x"


def evaluate_trend(oldest: float | None, latest: float | None, good_direction: str) -> tuple[str, str]:
    """Compare oldest vs. latest period and score against Good/Bad trend rules."""
    if oldest is None or latest is None:
        return "N/A", "N/A"

    diff = latest - oldest
    # Treat tiny changes (< 1% relative move) as Stable
    if abs(oldest) > 1e-9 and abs(diff / oldest) < 0.01:
        return "Flat", "Stable"

    direction = "Rising" if diff > 0 else "Falling"
    if (direction == "Rising" and good_direction == "rising") or (
        direction == "Falling" and good_direction == "falling"
    ):
        return direction, "Improving (Good)"
    return direction, "Deteriorating (Bad)"


def generate_fundamental_analysis(ticker_symbol: str, output_dir: str = "samples") -> str:
    ticker = ticker_symbol.upper().strip()
    os.makedirs(output_dir, exist_ok=True)

    company = Company(ticker)
    filings = company.get_filings(form="10-K").head(3)
    xbrls = XBRLS.from_filings(filings)

    inc_df = clean_statement_df(xbrls.statements.income_statement(view="standard").to_dataframe())
    bal_df = clean_statement_df(xbrls.statements.balance_sheet(view="standard").to_dataframe())

    inc_periods = get_period_cols(inc_df, max_years=3)
    bal_periods = get_period_cols(bal_df, max_years=3)
    periods = sorted(list(set(inc_periods).intersection(set(bal_periods))))

    if len(periods) < 2:
        raise ValueError(f"Not enough overlapping 10-K periods found for {ticker}.")

    # Pull Income Statement line items
    revenue = extract_series(
        inc_df, periods,
        ["RevenueFromContractWithCustomer", "Revenues", "SalesRevenueNet", "^Revenue$"],
        ["total net sales", "total revenue", "net sales", "revenues"],
    )
    cogs = extract_series(
        inc_df, periods,
        ["CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold"],
        ["total cost of sales", "cost of sales", "cost of revenue", "cost of goods sold"],
    )
    gross_profit = extract_series(
        inc_df, periods,
        ["GrossProfit"],
        ["total gross margin", "gross margin", "gross profit"],
    )
    net_income = extract_series(
        inc_df, periods,
        ["NetIncomeLoss", "^NetIncome$"],
        ["net income"],
    )

    # Pull Balance Sheet line items
    cash = extract_series(
        bal_df, periods,
        ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalents"],
        ["cash and cash equivalents"],
    )
    receivables = extract_series(
        bal_df, periods,
        ["AccountsReceivableNetCurrent", "ReceivablesNetCurrent"],
        ["accounts receivable"],
    )
    inventory = extract_series(
        bal_df, periods,
        ["InventoryNet", "Inventories"],
        ["inventories", "inventory"],
    )
    curr_assets = extract_series(
        bal_df, periods,
        ["AssetsCurrent"],
        ["total current assets"],
    )
    total_assets = extract_series(
        bal_df, periods,
        ["^Assets$", "us-gaap_Assets$"],
        ["total assets"],
    )
    curr_liab = extract_series(
        bal_df, periods,
        ["LiabilitiesCurrent"],
        ["total current liabilities"],
    )
    total_liab = extract_series(
        bal_df, periods,
        ["^Liabilities$", "us-gaap_Liabilities$"],
        ["total liabilities"],
    )
    equity = extract_series(
        bal_df, periods,
        ["StockholdersEquity", "ShareholdersEquity"],
        ["total shareholders' equity", "total stockholders' equity", "total equity"],
    )
    st_debt = extract_series(
        bal_df, periods,
        ["ShortTermBorrowings", "CommercialPaper", "LongTermDebtCurrent", "DebtCurrent"],
        ["commercial paper", "short-term debt", "current portion of long-term debt", "term debt"],
    )
    lt_debt = extract_series(
        bal_df, periods,
        ["LongTermDebtNoncurrent", "LongTermDebt"],
        ["long-term debt", "term debt"],
    )

    # Reconstruct Gross Profit and Total Liabilities if omitted on the face of the statement
    for p in periods:
        if gross_profit[p] is None and revenue[p] is not None and cogs[p] is not None:
            gross_profit[p] = revenue[p] - cogs[p]
        if total_liab[p] is None and total_assets[p] is not None and equity[p] is not None:
            total_liab[p] = total_assets[p] - equity[p]

    # Compute all 13 ratios across every period
    results: dict[str, dict[str, float | None]] = {name: {} for _, name, _, _ in RATIO_RULES}
    notes: list[str] = []

    for p in periods:
        inv_val = inventory[p] if inventory[p] is not None else 0.0
        nwc = (curr_assets[p] - curr_liab[p]) if (curr_assets[p] is not None and curr_liab[p] is not None) else None
        total_debt = None
        if st_debt[p] is not None or lt_debt[p] is not None:
            total_debt = (st_debt[p] or 0.0) + (lt_debt[p] or 0.0)

        results["Current Ratio"][p] = safe_div(curr_assets[p], curr_liab[p])
        results["Quick Ratio"][p] = safe_div(
            (curr_assets[p] - inv_val) if curr_assets[p] is not None else None,
            curr_liab[p],
        )
        results["Cash Ratio"][p] = safe_div(cash[p], curr_liab[p])
        results["Debt to Equity"][p] = safe_div(total_debt, equity[p])
        results["Current Liabilities to Inventory"][p] = safe_div(curr_liab[p], inventory[p])
        results["Total Liabilities to Net Worth"][p] = safe_div(total_liab[p], equity[p])

        dso_base = safe_div(receivables[p], revenue[p])
        results["Collection Period (DSO)"][p] = (dso_base * 365) if dso_base is not None else None
        results["Inventory Turnover"][p] = safe_div(cogs[p], inventory[p])
        results["Sales to Assets"][p] = safe_div(revenue[p], total_assets[p])

        if nwc is not None and nwc <= 0:
            results["Sales to Net Working Capital"][p] = None
            notes.append(f"Net Working Capital was negative in {p} (${nwc / 1e9:,.2f}B); Sales/NWC marked N/A.")
        else:
            results["Sales to Net Working Capital"][p] = safe_div(revenue[p], nwc)

        results["Gross Profit Margin"][p] = safe_div(gross_profit[p], revenue[p])
        results["Return on Assets (ROA)"][p] = safe_div(net_income[p], total_assets[p])
        results["Return on Equity (ROE)"][p] = safe_div(net_income[p], equity[p])

    # Build the Markdown Scorecard Table
    oldest_p, latest_p = periods[0], periods[-1]
    year_headers = [p[:4] for p in periods]

    md_lines = [
        f"# Fundamental Ratio & Trend Analysis: {company.name} ({ticker})",
        f"**Source:** SEC Form 10-K Historical XBRL Statements ({oldest_p} to {latest_p})\n",
        "## Multi-Year Fundamental Scorecard\n",
        f"| Category | Ratio | {' | '.join(year_headers)} | Trend ({year_headers[0]}->{year_headers[-1]}) | Good Rule | Signal |",
        f"| :--- | :--- | {' | '.join(['---:' for _ in year_headers])} | :--- | :--- | :--- |",
    ]

    improving = 0
    deteriorating = 0
    stable = 0

    for cat, name, unit, good_dir in RATIO_RULES:
        row_vals = [format_val(results[name][p], unit) for p in periods]
        trend, signal = evaluate_trend(results[name][oldest_p], results[name][latest_p], good_dir)

        if signal.startswith("Improving"):
            improving += 1
        elif signal.startswith("Deteriorating"):
            deteriorating += 1
        elif signal == "Stable":
            stable += 1

        md_lines.append(
            f"| {cat} | **{name}** | {' | '.join(row_vals)} | {trend} | {good_dir.title()} | {signal} |"
        )

    md_lines.append(
        f"\n**Scorecard Tally:** {improving} Improving | {deteriorating} Deteriorating | {stable} Stable"
    )

    if notes:
        md_lines.append("\n**Accounting Notes:**")
        for note in notes:
            md_lines.append(f"- {note}")

    scorecard_md = "\n".join(md_lines)

    # Ask Gemini Agent to interpret whether the company is doing better or worse
    client = genai.Client()
    system_prompt = """
    You are a Senior Fundamental Equity Analyst.
    You are given a deterministic multi-year SEC 10-K financial ratio scorecard.
    Your job is to judge whether the company is fundamentally getting BETTER or WORSE over the period.

    Rules:
    - Use ONLY the numbers in the table. Never invent metrics.
    - Explicitly call out real-world financial nuance (for example, why a tech or retail giant with
      negative Net Working Capital or a sub-1.0 Current Ratio can still be healthy, or whether a
      rising ROE is driven by margin expansion vs. leverage/buybacks).
    - Write clearly in Markdown with these sections:
      ## Overall Fundamental Verdict (Better, Mixed, or Worse + 1-paragraph summary)
      ## Pillar-by-Pillar Breakdown (Liquidity, Leverage & Solvency, Efficiency, Profitability & Return)
      ## What This Means for an Investment Pitch (Key strengths to pitch vs. metrics to defend in Q&A)
    """

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=f"Analyze this 10-K Fundamental Scorecard for {ticker}:\n\n{scorecard_md}",
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.3,
        ),
    )

    out_path = os.path.join(output_dir, f"{ticker}_fundamentals.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(scorecard_md + "\n\n---\n\n")
        f.write(response.text)

    print(f"Saved fundamental analysis to {out_path}")
    return out_path


if __name__ == "__main__":
    symbol = input("Enter a US stock ticker for 10-K ratio analysis (e.g., AAPL, WMT, MSFT): ").strip()
    generate_fundamental_analysis(symbol)
