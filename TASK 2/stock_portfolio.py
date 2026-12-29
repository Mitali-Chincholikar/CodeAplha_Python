"""
TASK 2 - Stock Portfolio Tracker (Advanced)

A complete, fully-featured stock portfolio tracker.

Advanced features beyond the basic requirements:
- Buy and sell stocks (partial sells supported)
- Average cost tracking per share -> real unrealized & realized P/L
- Hardcoded base price dictionary (as required) PLUS a manual
  "market data" price-update feature (still manual, no API) that
  persists to a JSON file
- Portfolio view: quantity, avg cost, current price, value, P/L,
  P/L % and % allocation of the total
- Full transaction history with dates
- CSV persistence: holdings + transactions saved and reloaded
- Input validation and graceful error handling throughout

Key concepts: dictionary, input/output, arithmetic, csv + json file handling.
No third-party libraries.
Run:  python3 stock_portfolio.py
"""

import csv
import datetime
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PORTFOLIO_FILE = os.path.join(SCRIPT_DIR, "portfolio.csv")
TRANSACTIONS_FILE = os.path.join(SCRIPT_DIR, "transactions.csv")
PRICES_FILE = os.path.join(SCRIPT_DIR, "prices.json")

# Hardcoded base stock prices (as required by the task)
BASE_PRICES = {
    "AAPL": 180.00,
    "TSLA": 250.00,
    "MSFT": 330.00,
    "GOOGL": 140.00,
    "AMZN": 155.00,
    "META": 300.00,
    "NVDA": 480.00,
    "AMD": 110.00,
    "INTC": 40.00,
    "IBM": 160.00,
}


def ask(prompt):
    """Read one line; returns None when input is closed."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return None


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def load_price_overrides():
    """Load manually-updated prices from JSON (user market data)."""
    try:
        with open(PRICES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return {k: float(v) for k, v in data.items()
                    if k in BASE_PRICES and float(v) > 0}
    except (OSError, ValueError, TypeError):
        pass
    return {}


def save_price_overrides(overrides):
    try:
        with open(PRICES_FILE, "w", encoding="utf-8") as f:
            json.dump(overrides, f, indent=2)
    except OSError:
        pass


def current_price(symbol, overrides):
    """Current price = manual override if set, else the base price."""
    if symbol in overrides:
        return overrides[symbol]
    return BASE_PRICES[symbol]


def get_positive_int(prompt, minimum=1):
    """Ask for a whole number >= minimum. Returns None on cancel/invalid."""
    raw = ask(prompt)
    if raw is None or raw.lower() in ("q", "quit", "exit"):
        return None
    try:
        value = int(raw)
    except ValueError:
        return None
    if value < minimum:
        return None
    return value


def get_positive_float(prompt):
    """Ask for a positive number. Returns None on cancel/invalid."""
    raw = ask(prompt)
    if raw is None or raw.lower() in ("q", "quit", "exit"):
        return None
    try:
        value = float(raw)
    except ValueError:
        return None
    if value <= 0:
        return None
    return value


def ask_symbol(allow_any=False):
    """Ask for a valid stock symbol."""
    raw = ask("Enter stock symbol (e.g. AAPL): ")
    if raw is None or raw.upper() in ("Q", "QUIT", "EXIT"):
        return None
    symbol = raw.upper()
    if symbol in BASE_PRICES:
        return symbol
    if allow_any:
        return symbol
    print(f"'{symbol}' is not available. Choose from: {', '.join(sorted(BASE_PRICES))}")
    return ask_symbol()


def buy_stock(portfolio, transactions, overrides):
    """Buy shares: updates quantity, average cost and logs the transaction."""
    print("\n--- BUY STOCK ---")
    symbol = ask_symbol()
    if symbol is None:
        return
    if symbol not in BASE_PRICES:
        print(f"'{symbol}' is not in our price list.")
        return

    quantity = get_positive_int("Enter quantity (shares): ")
    if quantity is None:
        print("Invalid or cancelled quantity.")
        return

    price = current_price(symbol, overrides)
    total = quantity * price

    holding = portfolio.get(symbol, {"quantity": 0, "avg_cost": price})
    old_qty = holding["quantity"]
    old_avg = holding["avg_cost"]

    new_qty = old_qty + quantity
    new_avg = (old_qty * old_avg + total) / new_qty if new_qty else price
    portfolio[symbol] = {"quantity": new_qty, "avg_cost": new_avg}

    transactions.append({
        "date": now(), "action": "BUY", "symbol": symbol,
        "quantity": quantity, "price": price, "total": total, "pl": "",
    })

    print(f"BUY  {quantity:>5} {symbol:<6} @ ${price:,.2f} = ${total:,.2f}")
    print(f"Total {symbol} position: {new_qty} shares, "
          f"avg cost ${new_avg:,.2f}")


def sell_stock(portfolio, transactions, overrides):
    """Sell shares: realizes P/L against average cost and logs it."""
    print("\n--- SELL STOCK ---")
    if not portfolio:
        print("You don't own any stocks yet.")
        return

    print("Your holdings: " + ", ".join(sorted(portfolio.keys())))
    symbol = ask_symbol()
    if symbol is None:
        return
    holding = portfolio.get(symbol)
    if not holding:
        print(f"You don't own any {symbol}.")
        return

    print(f"You hold {holding['quantity']} shares of {symbol} "
          f"(avg cost ${holding['avg_cost']:,.2f}).")
    quantity = get_positive_int("Enter quantity to sell: ", minimum=1)
    if quantity is None or quantity > holding["quantity"]:
        print("Invalid quantity.")
        return

    price = current_price(symbol, overrides)
    total = quantity * price
    pl = (price - holding["avg_cost"]) * quantity

    holding["quantity"] -= quantity
    if holding["quantity"] <= 0:
        del portfolio[symbol]

    transactions.append({
        "date": now(), "action": "SELL", "symbol": symbol,
        "quantity": quantity, "price": price, "total": total,
        "pl": f"{pl:,.2f}",
    })

    sign = "+" if pl >= 0 else ""
    print(f"SELL {quantity:>5} {symbol:<6} @ ${price:,.2f} = ${total:,.2f}")
    print(f"Realized P/L: {sign}${pl:,.2f}")
    if symbol in portfolio:
        print(f"Remaining {symbol} position: {portfolio[symbol]['quantity']} shares")
    else:
        print(f"{symbol} position fully closed.")


def update_price(overrides):
    """Manually update a stock's price (acts as user market data)."""
    print("\n--- UPDATE STOCK PRICE (MANUAL MARKET DATA) ---")
    symbol = ask_symbol()
    if symbol is None:
        return
    price = get_positive_float("Enter the new price: ")
    if price is None:
        print("Invalid price.")
        return

    base = BASE_PRICES[symbol]
    overrides[symbol] = price
    save_price_overrides(overrides)
    change = price - base
    sign = "+" if change >= 0 else ""
    print(f"{symbol} price updated: ${price:,.2f} "
          f"(base ${base:,.2f}, change {sign}${change:,.2f})")


def show_portfolio(portfolio, overrides):
    """Print the full portfolio with value, P/L and allocation."""
    if not portfolio:
        print("\nYour portfolio is empty. Add some stocks first.\n")
        return

    rows = []
    total_value = 0.0
    total_cost = 0.0

    for symbol in sorted(portfolio):
        h = portfolio[symbol]
        qty = h["quantity"]
        avg = h["avg_cost"]
        price = current_price(symbol, overrides)
        value = qty * price
        cost = qty * avg
        pl = value - cost
        pl_pct = (pl / cost * 100) if cost else 0.0
        total_value += value
        total_cost += cost
        rows.append((symbol, qty, avg, price, value, pl, pl_pct))

    header = (f"{'STOCK':<8}{'QTY':>6}{'AVG COST':>11}{'PRICE':>10}"
              f"{'VALUE':>12}{'P/L':>12}{'P/L%':>9}{'WEIGHT':>9}")
    print("\n" + "=" * len(header))
    print("            PORTFOLIO SUMMARY")
    print("=" * len(header))
    print(header)
    print("-" * len(header))

    for symbol, qty, avg, price, value, pl, pl_pct in rows:
        weight = (value / total_value * 100) if total_value else 0.0
        sign = "+" if pl >= 0 else ""
        print(f"{symbol:<8}{qty:>6}{avg:>11,.2f}{price:>10,.2f}"
              f"{value:>12,.2f}{sign}{pl:>11,.2f}{pl_pct:>8.1f}%{weight:>8.1f}%")

    print("-" * len(header))
    total_pl = total_value - total_cost
    total_pl_pct = (total_pl / total_cost * 100) if total_cost else 0.0
    sign = "+" if total_pl >= 0 else ""
    print(f"{'TOTAL':<8}{'':>6}{'':>11}{'':>10}{total_value:>12,.2f}"
          f"{sign}{total_pl:>11,.2f}{total_pl_pct:>8.1f}%")
    print("=" * len(header))
    print(f"Total invested (cost basis): ${total_cost:,.2f}")
    print(f"Total current value        : ${total_value:,.2f}")
    print(f"Total unrealized P/L       : {sign}${total_pl:,.2f} ({total_pl_pct:.1f}%)")
    print()


def show_transactions(transactions):
    """Print the transaction history."""
    if not transactions:
        print("\nNo transactions yet.\n")
        return

    header = f"{'DATE':<17}{'ACTION':<8}{'STOCK':<8}{'QTY':>6}{'PRICE':>10}{'TOTAL':>12}{'P/L':>12}"
    print("\n" + "=" * len(header))
    print("            TRANSACTION HISTORY")
    print("=" * len(header))
    print(header)
    print("-" * len(header))
    for t in transactions:
        print(f"{t['date']:<17}{t['action']:<8}{t['symbol']:<8}"
              f"{t['quantity']:>6}{t['price']:>10,.2f}{t['total']:>12,.2f}"
              f"{str(t['pl']):>12}")
    print("=" * len(header) + "\n")


def save_portfolio(portfolio, transactions):
    """Save holdings and transactions to CSV files."""
    try:
        with open(PORTFOLIO_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Stock", "Quantity", "AverageCost"])
            for symbol in sorted(portfolio):
                h = portfolio[symbol]
                writer.writerow([symbol, h["quantity"], f"{h['avg_cost']:.2f}"])

        with open(TRANSACTIONS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Action", "Symbol", "Quantity",
                             "Price", "Total", "RealizedP/L"])
            for t in transactions:
                writer.writerow([t["date"], t["action"], t["symbol"],
                                 t["quantity"], f"{t['price']:.2f}",
                                 f"{t['total']:.2f}", t["pl"]])

        print(f"Portfolio saved to '{os.path.basename(PORTFOLIO_FILE)}'.")
        print(f"Transactions saved to '{os.path.basename(TRANSACTIONS_FILE)}'.")
    except OSError as error:
        print(f"Could not save the files: {error}")


def load_portfolio(portfolio, transactions):
    """Load holdings and transactions from CSV files, if present."""
    loaded = 0

    if os.path.exists(PORTFOLIO_FILE):
        try:
            with open(PORTFOLIO_FILE, newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    symbol = (row.get("Stock") or "").strip().upper()
                    if symbol in BASE_PRICES:
                        try:
                            qty = int(row.get("Quantity", "0"))
                            avg = float(row.get("AverageCost", "0") or 0)
                            if qty > 0:
                                portfolio[symbol] = {"quantity": qty, "avg_cost": avg}
                                loaded += 1
                        except ValueError:
                            continue
        except OSError:
            pass

    if os.path.exists(TRANSACTIONS_FILE):
        try:
            with open(TRANSACTIONS_FILE, newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    try:
                        transactions.append({
                            "date": row.get("Date", ""),
                            "action": (row.get("Action") or "").upper(),
                            "symbol": (row.get("Symbol") or "").upper(),
                            "quantity": int(row.get("Quantity", "0")),
                            "price": float(row.get("Price", "0") or 0),
                            "total": float(row.get("Total", "0") or 0),
                            "pl": row.get("RealizedP/L", ""),
                        })
                    except ValueError:
                        continue
        except OSError:
            pass

    if loaded:
        print(f"Loaded {loaded} holding(s) from your saved portfolio.")
    else:
        print("No saved portfolio found - starting fresh.")


def show_menu():
    print("\n" + "=" * 44)
    print("      STOCK PORTFOLIO TRACKER")
    print("=" * 44)
    print("1. Buy a stock")
    print("2. Sell a stock")
    print("3. Update a stock price (market data)")
    print("4. View portfolio & total investment")
    print("5. View transaction history")
    print("6. Save portfolio to CSV")
    print("7. Load portfolio from CSV")
    print("8. Reset portfolio")
    print("0. Exit")
    print("=" * 44)


def main():
    overrides = load_price_overrides()
    portfolio = {}
    transactions = []
    load_portfolio(portfolio, transactions)

    while True:
        show_menu()
        choice = ask("Choose an option (0-8): ")
        if choice is None:
            break

        if choice == "1":
            buy_stock(portfolio, transactions, overrides)
        elif choice == "2":
            sell_stock(portfolio, transactions, overrides)
        elif choice == "3":
            update_price(overrides)
        elif choice == "4":
            show_portfolio(portfolio, overrides)
        elif choice == "5":
            show_transactions(transactions)
        elif choice == "6":
            save_portfolio(portfolio, transactions)
        elif choice == "7":
            portfolio.clear()
            transactions.clear()
            load_portfolio(portfolio, transactions)
        elif choice == "8":
            confirm = ask("Reset the whole portfolio and history? (yes/no): ")
            if confirm and confirm.lower() in ("yes", "y"):
                portfolio.clear()
                transactions.clear()
                print("Portfolio reset.")
            else:
                print("Reset cancelled.")
        elif choice == "0":
            if portfolio or transactions:
                print("Saving your portfolio before exit...")
                save_portfolio(portfolio, transactions)
            print("Bye! Your portfolio is saved.")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 8.")


if __name__ == "__main__":
    main()
