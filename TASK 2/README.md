# TASK 2 — Stock Portfolio Tracker (Advanced)

A fully-featured **stock portfolio tracker** in pure Python.

## How to run

```bash
python3 stock_portfolio.py
```

No dependencies, no installs needed.

## Features

- **Buy and sell** stocks with quantity validation
- **Average cost tracking** per share → real unrealized P/L and
  **realized P/L** on sells
- **Hardcoded base price dictionary** (as required) for 10 stocks:
  AAPL, TSLA, MSFT, GOOGL, AMZN, META, NVDA, AMD, INTC, IBM
- **Manual price-update menu** ("market data") — still manual, no API —
  persisted to `prices.json` so price changes survive restarts
- **Portfolio summary table**: quantity, avg cost, current price, value,
  P/L, P/L %, and each holding's % weight of the total
- **Totals**: cost basis (invested), current value, unrealized P/L + %
- **Transaction history** with timestamps (buys and sells)
- **CSV persistence**: holdings saved to `portfolio.csv`, transactions to
  `transactions.csv`, reloaded on next launch
- Full input validation and graceful error handling

## Key concepts used

`dictionary`, input/output, arithmetic, `csv` + `json` file handling.

## Menu

1. Buy a stock
2. Sell a stock
3. Update a stock price (market data)
4. View portfolio & total investment
5. View transaction history
6. Save portfolio to CSV
7. Load portfolio from CSV
8. Reset portfolio
0. Exit
