"""
TASK 2 - Stock Portfolio Tracker (CodeAlpha)

A fully working stock portfolio tracker.

Features (beyond the basic requirements):
- User adds stocks by name and quantity through a menu
- Hardcoded price dictionary (AAPL, TSLA, MSFT, GOOGL, AMZN, META, NVDA)
- Shows each holding, its cost, and its % of the total investment
- Total investment value calculated live
- Saves the portfolio to a CSV file
- Loads a previously saved CSV back into the app (real persistence)
- Validates stock names and quantities, handles bad input gracefully

Key concepts: dictionary, input/output, basic arithmetic, file handling (csv).
No third-party libraries.
Run:  python3 stock_portfolio.py
"""

import csv
import os

# Hardcoded stock prices (as required by the task)
STOCK_PRICES = {
    "AAPL": 180.00,
    "TSLA": 250.00,
    "MSFT": 330.00,
    "GOOGL": 140.00,
    "AMZN": 155.00,
    "META": 300.00,
    "NVDA": 480.00,
}

CSV_FILE = "portfolio.csv"


def get_float(prompt):
    """Ask for a number and return it as float, or None if invalid."""
    try:
        return float(input(prompt).strip())
    except ValueError:
        return None


def get_quantity():
    """Ask for a stock quantity: must be a whole number, 0 or more."""
    while True:
        raw = input("Enter quantity (number of shares): ").strip()
        if raw.lower() in ("q", "quit", "exit"):
            return None
        try:
            quantity = int(raw)
            if quantity < 0:
                print("Quantity cannot be negative. Try again.")
                continue
            return quantity
        except ValueError:
            print("Please enter a whole number (e.g. 10). Try again.")


def add_holding(portfolio):
    """Ask for a stock name + quantity and add it to the portfolio dict."""
    name = input("Enter stock name (e.g. AAPL): ").strip().upper()
    if name in ("Q", "QUIT", "EXIT"):
        return

    if name not in STOCK_PRICES:
        available = ", ".join(STOCK_PRICES.keys())
        print(f"'{name}' is not in our price list. Available: {available}")
        return

    quantity = get_quantity()
    if quantity is None:
        return

    if quantity == 0:
        print("A quantity of 0 adds nothing to the portfolio.")
        return

    portfolio[name] = portfolio.get(name, 0) + quantity
    price = STOCK_PRICES[name]
    print(f"Added {quantity} shares of {name} @ ${price:.2f} "
          f"= ${quantity * price:.2f}")


def remove_holding(portfolio):
    """Remove a whole position, or reduce its quantity."""
    if not portfolio:
        print("Your portfolio is empty.")
        return

    print("Your stocks: " + ", ".join(sorted(portfolio.keys())))
    name = input("Enter the stock to remove or reduce (e.g. AAPL): ").strip().upper()

    if name not in portfolio:
        print(f"You do not own any {name}.")
        return

    print(f"You currently hold {portfolio[name]} shares of {name}.")
    new_qty = get_quantity()
    if new_qty is None:
        return

    if new_qty == 0:
        del portfolio[name]
        print(f"Removed {name} from your portfolio.")
    elif new_qty < portfolio[name]:
        portfolio[name] -= new_qty
        print(f"{name} reduced to {portfolio[name]} shares.")
    else:
        print("That is not fewer than your current holding. Nothing changed.")


def show_portfolio(portfolio):
    """Print every holding, its value, and the total investment."""
    if not portfolio:
        print("\nYour portfolio is empty. Add some stocks first.\n")
        return

    total = 0.0
    print("\n" + "-" * 52)
    print(f"{'STOCK':<8}{'QTY':>8}{'PRICE':>12}{'VALUE':>14}")
    print("-" * 52)

    for name in sorted(portfolio):
        quantity = portfolio[name]
        price = STOCK_PRICES[name]
        value = quantity * price
        total += value
        print(f"{name:<8}{quantity:>8}{price:>12.2f}{value:>14.2f}")

    print("-" * 52)
    print(f"{'TOTAL':<8}{'':>8}{'':>12}{total:>14.2f}")
    print("-" * 52)

    # Allocation: each holding as a % of total investment
    print("\nAllocation:")
    for name in sorted(portfolio):
        value = portfolio[name] * STOCK_PRICES[name]
        percent = (value / total) * 100
        print(f"  {name}: {percent:.1f}%")
    print()


def save_portfolio(portfolio):
    """Save the portfolio to a CSV file so it survives closing the app."""
    if not portfolio:
        print("Nothing to save - your portfolio is empty.")
        return

    try:
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Stock", "Quantity"])
            for name, quantity in portfolio.items():
                writer.writerow([name, quantity])
        print(f"Portfolio saved to '{CSV_FILE}'.")
    except OSError as error:
        print(f"Could not save the file: {error}")


def load_portfolio(portfolio):
    """Load quantities from an existing CSV file, if present."""
    if not os.path.exists(CSV_FILE):
        print(f"No '{CSV_FILE}' found - starting fresh.")
        return

    try:
        with open(CSV_FILE, newline="") as f:
            reader = csv.DictReader(f)
            loaded = 0
            for row in reader:
                name = (row.get("Stock") or "").strip().upper()
                if name in STOCK_PRICES:
                    try:
                        quantity = int(row.get("Quantity", "0"))
                        if quantity > 0:
                            portfolio[name] = portfolio.get(name, 0) + quantity
                            loaded += 1
                    except ValueError:
                        continue
        if loaded:
            print(f"Loaded {loaded} holding(s) from '{CSV_FILE}'.")
        else:
            print(f"'{CSV_FILE}' had no valid holdings - starting fresh.")
    except OSError as error:
        print(f"Could not read the file: {error}")


def show_menu():
    print("\n" + "=" * 40)
    print("   STOCK PORTFOLIO TRACKER")
    print("=" * 40)
    print("1. Add a stock")
    print("2. Remove / reduce a stock")
    print("3. View portfolio & total investment")
    print("4. Save portfolio to CSV")
    print("5. Load portfolio from CSV")
    print("0. Exit")
    print("=" * 40)


def main():
    portfolio = {}
    load_portfolio(portfolio)

    while True:
        show_menu()
        choice = input("Choose an option (0-5): ").strip()

        if choice == "1":
            add_holding(portfolio)
        elif choice == "2":
            remove_holding(portfolio)
        elif choice == "3":
            show_portfolio(portfolio)
        elif choice == "4":
            save_portfolio(portfolio)
        elif choice == "5":
            portfolio.clear()
            load_portfolio(portfolio)
        elif choice == "0":
            if portfolio:
                print("Saving your portfolio before exit...")
                save_portfolio(portfolio)
            print("Bye! Your portfolio is saved.")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 5.")


if __name__ == "__main__":
    main()
