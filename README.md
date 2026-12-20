# FAANG Stock Rotation Strategy Backtest

> **Interactive showcase & video walkthrough:** [akashdesai.dev/research/faang](https://akashdesai.dev/research/faang) — part of [Akash Desai's living archive](https://akashdesai.dev).

This project backtests a "whacky" investment strategy: **Rotating 100% of the portfolio annually into the worst-performing FAANG stock of the previous year.**

## Period
**2015 - 2025**

## Strategy Rules
1.  **Universe**: FAANG stocks (META, AMZN, AAPL, NFLX, GOOGL).
2.  **Selection**: At the start of each year, invest entirely in the stock that had the lowest return in the previous calendar year.
3.  **Rebalancing**: Sell the current holding at year-end and buy the new selection.
4.  **Taxes**: Assumes 15% Long Term Capital Gains tax on realized gains. Losses are carried forward to offset future gains.

## Results
The strategy significantly outperformed the S&P 500 (SPY), Vanguard S&P 500 (VOO), and Vanguard Growth (VUG) benchmarks.

- **Strategy Final Value**: **~$195,474** (Starting from $10,000)
- **Benchmark (SPY)**: ~$40,251

![Performance Chart](performance_chart.png)

## Usage
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the backtest:
    ```bash
    python3 backtest.py
    ```
3.  View results in terminal or `report.md`.

## Disclaimer
This is for educational purposes only. Past performance is not indicative of future results. The strategy is highly volatile and non-diversified.
