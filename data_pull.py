import os
import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt


def fetch_stock_summary(ticker_symbol: str, output_dir: str = "samples"):
    os.makedirs(output_dir, exist_ok=True)
    ticker = yf.Ticker(ticker_symbol.upper())
    info = ticker.info
    hist = ticker.history(period="1y").dropna(subset=["Close"])

    if hist.empty:
        raise ValueError(f"No price data found for {ticker_symbol}")

    # Calculate 1Y return and annualized volatility
    hist["Daily_Return"] = hist["Close"].pct_change()
    one_year_return = (hist["Close"].iloc[-1] / hist["Close"].iloc[0]) - 1
    ann_volatility = hist["Daily_Return"].std() * np.sqrt(252)

    # Pull core metrics safely
    metrics = {
        "Company": info.get("longName", ticker_symbol.upper()),
        "Sector": info.get("sector", "N/A"),
        "Current Price": f"${info.get('currentPrice', hist['Close'].iloc[-1]):,.2f}",
        "Market Cap": f"${info.get('marketCap', 0) / 1e9:,.2f}B" if info.get("marketCap") else "N/A",
        "Trailing P/E": f"{info.get('trailingPE'):.2f}x" if info.get("trailingPE") else "N/A",
        "Forward P/E": f"{info.get('forwardPE'):.2f}x" if info.get("forwardPE") else "N/A",
        "EV / EBITDA": f"{info.get('enterpriseToEbitda'):.2f}x" if info.get("enterpriseToEbitda") else "N/A",
        "Profit Margin": f"{info.get('profitMargins', 0) * 100:.2f}%" if info.get("profitMargins") else "N/A",
        "1Y Total Return": f"{one_year_return * 100:.2f}%",
        "Annualized Volatility": f"{ann_volatility * 100:.2f}%",
        "Debt to Equity": f"{info.get('debtToEquity') / 100:.2f}x" if info.get("debtToEquity") else "N/A",
        "Free Cash Flow": f"${info.get('freeCashflow') / 1e9:,.2f}B" if info.get("freeCashflow") else "N/A",
        "Daily volatility": f"{hist['Daily_Return'].std() * 100:.2f}%" if hist['Daily_Return'].std() else "N/A"
    }

    # Formula or definition shown under each metric in the summary
    formulas = {
        "Sector": "Definition: Industry classification of the company's primary business, as reported by Yahoo Finance",
        "Current Price": "Definition: Latest market price of one share, as reported by Yahoo Finance",
        "Market Cap": "Current Share Price × Shares Outstanding",
        "Trailing P/E": "Current Share Price ÷ Trailing 12-Month Diluted EPS",
        "Forward P/E": "Current Share Price ÷ Expected EPS for the Next 12 Months",
        "EV / EBITDA": "Enterprise Value ÷ EBITDA, where Enterprise Value = Market Cap + Total Debt + Preferred Stock + Minority Interest − Cash and Cash Equivalents",
        "Profit Margin": "Net Income ÷ Total Revenue",
        "1Y Total Return": "(Latest Closing Price ÷ Closing Price at the Start of the 1-Year Period) − 1",
        "Annualized Volatility": "Standard Deviation of Daily Returns × √252, where Daily Return = (Today's Close ÷ Previous Day's Close) − 1",
        "Debt to Equity": "Total Debt ÷ Shareholders' Equity (Yahoo Finance reports this as a percentage, so the displayed multiple = Yahoo debtToEquity ÷ 100)",
        "Free Cash Flow": "Cash Flow from Operations − Capital Expenditures",
        "Daily volatility": "Standard Deviation of Daily Returns, where Daily Return = (Today's Close ÷ Previous Day's Close) − 1",
    }

    # Save clean Markdown summary
    md_lines = [f"# Financial Summary: {metrics['Company']} ({ticker_symbol.upper()})\n"]
    md_lines.append("| Metric | Value |")
    md_lines.append("| :--- | :--- |")
    for k, v in metrics.items():
        if k != "Company":
            formula = formulas.get(k)
            if formula and formula.startswith("Definition: "):
                note = formula
            elif formula:
                note = f"Formula: {formula}"
            else:
                note = None
            label = f"{k}<br>*{note}*" if note else k
            md_lines.append(f"| {label} | {v} |")

    md_path = os.path.join(output_dir, f"{ticker_symbol.upper()}_summary.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    # Save 1Y price chart
    plt.figure(figsize=(10, 5))
    plt.plot(hist.index, hist["Close"], label="Close Price", linewidth=2)
    plt.title(f"{ticker_symbol.upper()} 1-Year Closing Price")
    plt.xlabel("Date")
    plt.ylabel("Price (USD)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, f"{ticker_symbol.upper()}_price_chart.png")
    plt.savefig(chart_path)
    plt.close()

    print(f"Saved summary to {md_path}")
    print(f"Saved chart to {chart_path}")


if __name__ == "__main__":
    symbol = input("Enter a US stock ticker (e.g., AAPL, MSFT, JPM): ").strip()
    fetch_stock_summary(symbol)
