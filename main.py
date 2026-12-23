from data_pull import fetch_stock_summary
from sec_agent import fetch_latest_10k
from fundamentals_agent import generate_fundamental_analysis
from analyst_agent import generate_research_memo


def run_pipeline(ticker_symbol: str):
    ticker = ticker_symbol.upper().strip()
    print(f"\n--- Running Multi-Agent Equity Research Pipeline for {ticker} ---\n")

    print("[1/4] Market Data Agent: pulling price history, ratios, and chart...")
    fetch_stock_summary(ticker)

    print("\n[2/4] SEC Filings Agent: pulling latest 10-K statements, Risk Factors, and MD&A...")
    fetch_latest_10k(ticker)

    print("\n[3/4] Fundamentals Agent: calculating multi-year 10-K ratios and trend analysis...")
    generate_fundamental_analysis(ticker)

    print("\n[4/4] Lead Analyst Agent: synthesizing market data + 10-K into Equity Research Memo...")
    generate_research_memo(ticker)

    print(
        f"\nDone! Check the samples/ folder for {ticker}_summary.md, {ticker}_10k_extract.md, "
        f"{ticker}_fundamentals.md, {ticker}_memo.md, and {ticker}_price_chart.png."
    )


if __name__ == "__main__":
    symbol = input("Enter a US stock ticker to research (e.g., AAPL, MSFT, NVDA): ").strip()
    run_pipeline(symbol)
