# TASK 2 — Stock Portfolio Tracker

A fully working **stock portfolio tracker** written in pure Python.

## How to run

```bash
python3 stock_portfolio.py
```

No dependencies, no installs needed.

## What it does

- Menu-driven: add stocks by **name and quantity**
- Uses a **hardcoded price dictionary** (AAPL 180, TSLA 250, MSFT 330,
  GOOGL 140, AMZN 155, META 300, NVDA 480)
- Calculates each holding's value and the **total investment value**
- Shows each stock's **percentage allocation** of the portfolio
- Can **remove** a stock or reduce its quantity
- **Saves the portfolio to a CSV file** (`portfolio.csv`) and **loads it back**
  on the next run — real persistence, not just printed output
- Validates input: unknown stock names, invalid quantities, bad menu choices

## Key concepts used

`dictionary`, input/output, basic arithmetic, file handling (`csv`).

## Sample output

```
STOCK    QTY     PRICE     VALUE
AAPL        10   180.00   1800.00
TSLA         2   250.00    500.00
-----------------------------------------
TOTAL                 2300.00
```
