import os
import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt


def run_relative_performance(
    ticker_symbol: str,
    peers: list[str] | None = None,
    period: str = "1y",
    risk_free_rate: float = 0.04,
    output_dir: str = "samples",
) -> tuple[str, str]:
    ticker = ticker_symbol.upper().strip()
    peer_list = [p.upper().strip() for p in (peers or []) if p.strip() and p.upper().strip() != ticker]
    benchmark = "^GSPC"  # S&P 500 Index
    all_symbols = [ticker, benchmark] + peer_list

    os.makedirs(output_dir, exist_ok=True)

    # Pull closing prices for each symbol and align to shared trading dates
    price_series = {}
    for sym in all_symbols:
        hist = yf.Ticker(sym).history(period=period)
        if hist.empty:
            raise ValueError(f"No historical price data found for {sym}")
        # Strip timezone so all indices align cleanly
        series = hist["Close"].copy()
        series.index = series.index.tz_localize(None)
        price_series[sym] = series

    prices = pd.DataFrame(price_series).dropna()
    returns = prices.pct_change().dropna()

    # Rebase all series to 100 on Day 1
    rebased = (prices / prices.iloc[0]) * 100

    # Calculate running drawdown for each series
    drawdowns = (prices / prices.cummax()) - 1

    # Compute institutional risk & relative metrics
    mkt_returns = returns[benchmark]
    mkt_var = mkt_returns.var()
    mkt_total_ret = (prices[benchmark].iloc[-1] / prices[benchmark].iloc[0]) - 1

    rows = []
    for sym in all_symbols:
        label = "S&P 500 (^GSPC)" if sym == benchmark else sym
        r = returns[sym]
        total_ret = (prices[sym].iloc[-1] / prices[sym].iloc[0]) - 1
        excess_ret = total_ret - mkt_total_ret
        ann_vol = r.std() * np.sqrt(252)
        sharpe = (total_ret - risk_free_rate) / ann_vol if ann_vol > 0 else np.nan
        beta = r.cov(mkt_returns) / mkt_var if mkt_var > 0 else np.nan
        corr = r.corr(mkt_returns)
        max_dd = drawdowns[sym].min()

        rows.append({
            "Asset": label,
            "1Y Return": f"{total_ret * 100:+.2f}%",
            "vs. S&P 500": f"{excess_ret * 100:+.2f}%" if sym != benchmark else "0.00%",
            "Beta": f"{beta:.2f}",
            "Ann. Volatility": f"{ann_vol * 100:.2f}%",
            "Sharpe Ratio": f"{sharpe:.2f}",
            "Max Drawdown": f"{max_dd * 100:.2f}%",
            "S&P Corr": f"{corr:.2f}",
        })

    # 1. Save clean Markdown table
    md_lines = [
        f"# Relative Performance & Risk Analysis: {ticker} ({period.upper()})",
        f"**Benchmark:** S&P 500 (`^GSPC`) | **Risk-Free Rate Assumed:** {risk_free_rate * 100:.1f}%\n",
        "| Asset | 1Y Return | vs. S&P 500 | Beta | Ann. Volatility | Sharpe Ratio | Max Drawdown | S&P Corr |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        md_lines.append(
            f"| **{row['Asset']}** | {row['1Y Return']} | {row['vs. S&P 500']} | {row['Beta']} | "
            f"{row['Ann. Volatility']} | {row['Sharpe Ratio']} | {row['Max Drawdown']} | {row['S&P Corr']} |"
        )

    md_path = os.path.join(output_dir, f"{ticker}_relative_perf.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    # 2. Save 2-panel institutional chart (Rebased Growth + Drawdown)
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]}
    )

    # Top panel: Growth of $100
    ax1.plot(rebased.index, rebased[ticker], label=ticker, linewidth=2.4, color="#1f77b4")
    ax1.plot(rebased.index, rebased[benchmark], label="S&P 500", linewidth=2.0, linestyle="--", color="#222222")
    peer_colors = ["#ff7f0e", "#2ca02c", "#9467bd"]
    for i, peer in enumerate(peer_list):
        ax1.plot(
            rebased.index,
            rebased[peer],
            label=peer,
            linewidth=1.5,
            alpha=0.8,
            color=peer_colors[i % len(peer_colors)],
        )

    ax1.axhline(100, color="gray", linestyle=":", linewidth=1)
    ax1.set_title(f"{ticker} Relative Performance vs. S&P 500 & Peers (Rebased to 100, {period.upper()})")
    ax1.set_ylabel("Indexed Value (Start = 100)")
    ax1.legend(loc="upper left")
    ax1.grid(True, alpha=0.3)

    # Bottom panel: Underwater Drawdown (Target vs. S&P 500)
    ax2.fill_between(drawdowns.index, drawdowns[ticker] * 100, 0, color="#d62728", alpha=0.25, label=f"{ticker} Drawdown")
    ax2.plot(drawdowns.index, drawdowns[ticker] * 100, color="#d62728", linewidth=1.4)
    ax2.plot(drawdowns.index, drawdowns[benchmark] * 100, color="#222222", linestyle="--", linewidth=1.2, label="S&P 500 Drawdown")
    ax2.set_ylabel("Drawdown (%)")
    ax2.set_xlabel("Date")
    ax2.legend(loc="lower left")
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    chart_path = os.path.join(output_dir, f"{ticker}_relative_perf.png")
    plt.savefig(chart_path, dpi=140)
    plt.close()

    print(f"Saved relative performance table to {md_path}")
    print(f"Saved 2-panel chart to {chart_path}")
    return md_path, chart_path


if __name__ == "__main__":
    symbol = input("Enter target US stock ticker (e.g., AAPL): ").strip()
    peers_input = input("Enter up to 3 peer tickers separated by commas (e.g., MSFT, GOOGL): ").strip()
    peer_tickers = [p.strip() for p in peers_input.split(",") if p.strip()] if peers_input else []
    run_relative_performance(symbol, peer_tickers)
