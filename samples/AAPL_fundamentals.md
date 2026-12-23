# Fundamental Ratio & Trend Analysis: Apple Inc. (AAPL)
**Source:** SEC Form 10-K Historical XBRL Statements (2024-09-28 to 2026-09-26)

## Multi-Year Fundamental Scorecard

| Category | Ratio | 2024 | 2025 | 2026 | Trend (2024->2026) | Good Rule | Signal |
| :--- | :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| Liquidity | **Current Ratio** | 0.18x | 0.22x | 0.29x | Rising | Rising | Improving (Good) |
| Liquidity | **Quick Ratio** | 0.09x | 0.13x | 0.07x | Falling | Rising | Deteriorating (Bad) |
| Liquidity | **Cash Ratio** | 0.38x | 0.54x | 0.55x | Rising | Rising | Improving (Good) |
| Leverage & Solvency | **Debt to Equity** | 0.26x | 0.24x | 0.17x | Falling | Falling | Improving (Good) |
| Leverage & Solvency | **Current Liabilities to Inventory** | 10.75x | 11.61x | 4.55x | Falling | Falling | Improving (Good) |
| Leverage & Solvency | **Total Liabilities to Net Worth** | 0.84x | 0.79x | 0.72x | Falling | Falling | Improving (Good) |
| Efficiency & Activity | **Collection Period (DSO)** | 31.2d | 34.9d | 33.4d | Rising | Falling | Deteriorating (Bad) |
| Efficiency & Activity | **Inventory Turnover** | 28.87x | 38.64x | 16.86x | Falling | Rising | Deteriorating (Bad) |
| Efficiency & Activity | **Sales to Assets** | 1.07x | 1.16x | 1.18x | Rising | Rising | Improving (Good) |
| Efficiency & Activity | **Sales to Net Working Capital** | N/A | N/A | N/A | N/A | Rising | N/A |
| Profitability & Return | **Gross Profit Margin** | 46.21% | 46.91% | 48.79% | Rising | Rising | Improving (Good) |
| Profitability & Return | **Return on Assets (ROA)** | 25.68% | 31.18% | 32.67% | Rising | Rising | Improving (Good) |
| Profitability & Return | **Return on Equity (ROE)** | 25.68% | 31.18% | 32.67% | Rising | Rising | Improving (Good) |

**Scorecard Tally:** 9 Improving | 3 Deteriorating | 0 Stable

**Accounting Notes:**
- Net Working Capital was negative in 2024-09-28 ($-64.02B); Sales/NWC marked N/A.
- Net Working Capital was negative in 2025-09-27 ($-51.80B); Sales/NWC marked N/A.
- Net Working Capital was negative in 2026-09-26 ($-47.24B); Sales/NWC marked N/A.

---

## Overall Fundamental Verdict

**Verdict: Better (with Inventory & Data-Integrity Caveats)**

Based strictly on the 2024–2026 SEC 10-K scorecard (9 Improving | 3 Deteriorating | 0 Stable), Apple Inc. is fundamentally getting **better**. The core engines of value creation are strengthening across the board: Gross Profit Margin expanded +258 bps (46.21% to 48.79%), Sales to Assets rose from 1.07x to 1.18x, ROA jumped +699 bps (25.68% to 32.67%), and balance-sheet risk decreased as Debt to Equity fell (0.26x to 0.17x), Total Liabilities to Net Worth dropped (0.84x to 0.72x), and Cash Ratio improved (0.38x to 0.55x). That said, a disciplined analyst should not take the 9–3 headline tally at face value: 2026 shows a sharp working-capital shift tied to inventory (Inventory Turnover more than halved YoY from 38.64x to 16.86x, while Quick Ratio slipped to 0.07x), and the automated scorecard exhibits two clear accounting-mapping anomalies (Cash Ratio exceeding Current Ratio, and ROE matching ROA identically) that must be reconciled against the raw 10-K footnotes before relying on those exact ratio levels.

---

## Pillar-by-Pillar Breakdown

### Liquidity
* **Scorecard Movement:** Current Ratio rose (0.18x → 0.22x → 0.29x, **Good**), Cash Ratio rose (0.38x → 0.54x → 0.55x, **Good**), while Quick Ratio fell overall (0.09x → 0.13x → 0.07x, **Bad**). Net Working Capital remained negative across all three years but became less negative by $16.78B total: -$64.02B (2024) → -$51.80B (2025) → -$47.24B (2026).
* **Analyst Nuance (Sub-1.0x Liquidity & Negative NWC):** For a scale consumer-tech and retail operator, a sub-1.0x Current Ratio and negative Net Working Capital are not automatically distress signals. Companies with strong customer pull and bargaining power over suppliers routinely collect cash quickly while financing operations through current liabilities (negative cash conversion cycle). Notably, Cash Ratio rising from 0.38x to 0.55x suggests stronger immediate cash coverage relative to the table’s denominator.
* **Data Anomaly Flag:** Under standard GAAP definitions, Cash is a subset of Quick Assets, which is a subset of Current Assets—meaning Cash Ratio cannot exceed Quick Ratio or Current Ratio. Here, Cash Ratio (0.55x in 2026) is well above both Current Ratio (0.29x) and Quick Ratio (0.07x). This strongly indicates an XBRL line-item mapping quirk in the underlying automated extraction (for example, mismatched scope for marketable securities, restricted assets, or current asset sub-components) rather than a literal shortfall of liquid assets relative to cash.

### Leverage & Solvency
* **Scorecard Movement:** Debt to Equity declined steadily (0.26x → 0.24x → 0.17x, **Good**), Total Liabilities to Net Worth improved (0.84x → 0.79x → 0.72x, **Good**), and Current Liabilities to Inventory plunged (10.75x → 11.61x → 4.55x, **Good**).
* **Analyst Nuance:** The broad solvency trajectory is unmistakably constructive: reported debt and total liabilities are shrinking meaningfully relative to equity/net worth across every year in the period. However, be cautious about celebrating the dramatic drop in **Current Liabilities to Inventory** (11.61x to 4.55x in 2026, -7.06x YoY) purely as a solvency win. Paired with the collapse in Inventory Turnover over the exact same year, that ratio compression points to a sharply larger inventory denominator—not just lighter short-term liabilities. Note also that the reported Debt to Equity (0.17x) and Total Liabilities to Net Worth (0.72x) reflect whatever equity base this XBRL parser pulled, which appears unusually large relative to liabilities and warrants checking directly against the balance sheet.

### Efficiency & Activity
* **Scorecard Movement:** Sales to Assets improved (1.07x → 1.16x → 1.18x, **Good**), Collection Period (DSO) worsened over the full window (31.2d → 34.9d → 33.4d, **Bad**), Inventory Turnover deteriorated sharply (28.87x → 38.64x → 16.86x, **Bad**), and Sales to Net Working Capital is N/A due to persistent negative NWC.
* **Analyst Nuance:** This is the most mixed pillar and the main area of fundamental watch.
  * **Asset Efficiency:** Sales to Assets expanding +0.11x (1.07x to 1.18x) is a genuine positive, showing the asset base is generating more top-line revenue per dollar of assets.
  * **Receivables (DSO):** While flagged as **Deteriorating** over 2024→2026 (+2.2 days), the sequential trend actually improved in 2026—down 1.5 days from 2025’s 34.9d peak to 33.4d. It is a mild headwind, not a runaway problem.
  * **Inventory Turnover:** This is the single biggest red flag in the scorecard. After jumping from 28.87x (2024) to 38.64x (2025), turnover fell more than half (-21.78x YoY, or -56.4%) to 16.86x in 2026 (-12.01x vs. 2024). In the real world, a swing that sharp demands an explanation: it could reflect deliberate strategic inventory building (component securing or product-launch staging) or slower sell-through / channel inventory accumulation. Pairing this with the drop in Quick Ratio (which excludes inventory) from 0.13x to 0.07x reinforces that capital shifted into inventory in 2026.

### Profitability & Return
* **Scorecard Movement:** Gross Profit Margin expanded every year (46.21% → 46.91% → 48.79%, **Good**; +70 bps in 2025, +188 bps in 2026, +258 bps total). ROA climbed (25.68% → 31.18% → 32.67%, **Good**; +699 bps total), and ROE printed the exact same figures (25.68% → 31.18% → 32.67%, **Good**).
* **Analyst Nuance (Margin vs. Leverage/Buybacks Driver):** A key question for any analyst is whether rising ROE is high-quality (margin expansion and asset turns) or engineered (higher leverage or aggressive buybacks shrinking book equity). Strictly within the numbers provided here, leverage is **falling** (Debt to Equity: 0.26x → 0.17x; Total Liabilities to Net Worth: 0.84x → 0.72x), while both **Gross Profit Margin** (+258 bps) and **Sales to Assets** (1.07x → 1.18x) are **rising**. That points to **operating performance—specifically pricing power, mix, or cost efficiency plus asset turnover—driving the higher returns rather than financial leverage**.
* **Data Anomaly Flag:** Under DuPont decomposition, ROE equals ROA multiplied by Assets/Equity. Whenever Total Liabilities to Net Worth is non-zero (here 0.84x, 0.79x, 0.72x), Equity is smaller than Total Assets, so ROE **cannot** equal ROA identically across three consecutive years. The fact that both are exactly 25.68%, 31.18%, and 32.67% indicates a formula or XBRL-tag substitution error in one of the two ratios in this scorecard. Do not cite ROE independently until verified against raw 10-K stockholders' equity.

---

## What This Means for an Investment Pitch

### Key Strengths to Pitch
* **Durable Margin Expansion:** Gross Profit Margin rising +258 bps over two years—with acceleration from +70 bps in 2025 to +188 bps in 2026 (reaching 48.79%)—is the strongest fundamental proof point for pricing power, mix shift, and unit economics.
* **High-Quality Return Expansion (Operations, Not Debt):** ROA expanded +699 bps (25.68% to 32.67%) alongside higher Sales to Assets (1.07x to 1.18x) and *lower* reported Debt to Equity (0.26x to 0.17x). Returns are compounding from core asset productivity rather than balance-sheet risk.
* **Stronger Balance-Sheet Cushion:** Every solvency metric moved in the right direction—Total Liabilities to Net Worth fell from 0.84x to 0.72x, Debt to Equity fell from 0.26x to 0.17x, and Cash Ratio improved from 0.38x to 0.55x.
* **Stabilizing Working Capital Footprint:** Although Net Working Capital remains negative (-$47.24B in 2026), it narrowed by $16.78B since 2024 (-$64.02B), and DSO pulled back sequentially from 34.9d (2025) to 33.4d (2026).

### Metrics to Defend in Q&A
* **The 2026 Inventory Turnover Plunge (38.64x → 16.86x):** Expect immediate pushback here. You must be prepared to distinguish between intentional supply-chain/launch staging and softening demand or excess stock—and address why Quick Ratio dropped nearly in half (0.13x → 0.07x) and Current Liabilities to Inventory compressed (11.61x → 4.55x) in the exact same year.
* **DSO Above 2024 Levels (31.2d → 33.4d):** Although 2026 improved vs. 2025 (34.9d), skeptics will ask whether the +2.2d overall lengthening reflects shifting channel mix, enterprise/financing terms, or slightly looser collections.
* **Negative NWC & Sub-1.0x Liquidity Ratios (Current Ratio 0.29x, Quick Ratio 0.07x):** Generalist investors often balk at sub-1.0x liquidity and -$47.24B NWC. Frame this clearly around the negative cash conversion cycle typical of dominant consumer ecosystems—while also proactively reconciling the scorecard's own XBRL anomalies.
* **Scorecard Data Integrity (Cash Ratio > Current Ratio; ROA ≡ ROE):** A sharp Investment Committee member will immediately spot that Cash Ratio (0.55x) cannot exceed Current Ratio (0.29x) and that ROE cannot equal ROA identically (32.67%) when Total Liabilities to Net Worth is 0.72x. Own this upfront: confirm you will verify the raw 10-K balance-sheet line items (especially current assets, cash/marketable securities, and book equity) rather than defending automated XBRL ratios blindly.