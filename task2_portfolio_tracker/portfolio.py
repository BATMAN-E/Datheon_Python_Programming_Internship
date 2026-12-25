"""Investment portfolio tracker: record holdings, show gain/loss, save a CSV summary."""

import csv
import math
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent
TICKER_FILE = BASE_DIR / "constituents.csv"
OUTPUT_FILE = BASE_DIR / "portfolio_summary.csv"


def load_tickers():
    """Return {symbol: company name} from the S&P 500 dataset."""
    try:
        with open(TICKER_FILE, newline="", encoding="utf-8") as file:
            return {row["Symbol"]: row["Security"] for row in csv.DictReader(file)}
    except FileNotFoundError:
        print("Ticker list not found; company names will be blank.")
        return {}


def fetch_price(ticker):
    """Return the latest price from yfinance, or None if it is unavailable."""
    try:
        import yfinance as yf

        history = yf.Ticker(ticker.replace(".", "-")).history(period="5d")
        return float(history["Close"].dropna().iloc[-1])
    except Exception:  # not installed, offline, or unknown ticker
        return None


def ask_number(prompt):
    """Keep asking until the user enters a positive number."""
    while True:
        try:
            value = float(input(prompt).strip())
            if value > 0 and math.isfinite(value):
                return value
        except ValueError:
            pass
        print("Please enter a number greater than 0.")


def add_position(portfolio, ticker, buy_price, quantity):
    """Add a holding. Buying the same ticker again averages the buy price."""
    if ticker in portfolio:
        old = portfolio[ticker]
        total = old["quantity"] + quantity
        old["buy_price"] = (old["buy_price"] * old["quantity"] + buy_price * quantity) / total
        old["quantity"] = total
    else:
        portfolio[ticker] = {"buy_price": buy_price, "quantity": quantity}


def summarize(portfolio):
    """Return one row per holding plus the portfolio totals."""
    rows = []
    for ticker, p in portfolio.items():
        invested = p["buy_price"] * p["quantity"]
        value = p["current_price"] * p["quantity"]
        rows.append({
            "ticker": ticker,
            "company": p.get("company", ""),
            "quantity": p["quantity"],
            "buy_price": round(p["buy_price"], 2),
            "current_price": round(p["current_price"], 2),
            "invested": round(invested, 2),
            "market_value": round(value, 2),
            "gain_loss": round(value - invested, 2),
            "gain_loss_pct": round((value - invested) / invested * 100, 2),
        })
    invested = sum(p["buy_price"] * p["quantity"] for p in portfolio.values())
    value = sum(p["current_price"] * p["quantity"] for p in portfolio.values())
    totals = {
        "ticker": "TOTAL",
        "invested": round(invested, 2),
        "market_value": round(value, 2),
        "gain_loss": round(value - invested, 2),
        "gain_loss_pct": round((value - invested) / invested * 100, 2),
    }
    return rows, totals


def print_report(rows, totals):
    print(f"\n{'Ticker':<8}{'Qty':>9}{'Buy':>11}{'Now':>11}{'Value':>13}{'Gain/Loss':>13}{'%':>9}")
    print("-" * 74)
    for r in rows:
        print(f"{r['ticker']:<8}{r['quantity']:>9g}{r['buy_price']:>11.2f}{r['current_price']:>11.2f}"
              f"{r['market_value']:>13.2f}{r['gain_loss']:>+13.2f}{r['gain_loss_pct']:>+9.2f}")
    print("-" * 74)
    print(f"Total invested : {totals['invested']:.2f}")
    print(f"Market value   : {totals['market_value']:.2f}")
    print(f"Gain/Loss      : {totals['gain_loss']:+.2f} ({totals['gain_loss_pct']:+.2f}%)")


def save_csv(rows, totals, path=OUTPUT_FILE):
    fields = ["logged_at", "ticker", "company", "quantity", "buy_price", "current_price",
              "invested", "market_value", "gain_loss", "gain_loss_pct"]
    stamp = datetime.now().isoformat(timespec="seconds")
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in rows + [totals]:
            writer.writerow({"logged_at": stamp, **row})


def main():
    tickers = load_tickers()
    portfolio = {}
    print("=== Portfolio Tracker ===")

    while True:
        ticker = input("\nTicker symbol (press Enter to finish): ").strip().upper()
        if not ticker:
            break
        if ticker not in tickers:
            print(f"Note: {ticker} is not in the S&P 500 list.")
        buy_price = ask_number("Buy price per share: ")
        quantity = ask_number("Number of shares: ")

        current = portfolio.get(ticker, {}).get("current_price") or fetch_price(ticker)
        if current is None:
            current = ask_number("Live price unavailable. Enter current price: ")

        add_position(portfolio, ticker, buy_price, quantity)
        portfolio[ticker].update(current_price=current, company=tickers.get(ticker, ""))

    if not portfolio:
        print("No holdings entered.")
        return

    rows, totals = summarize(portfolio)
    print_report(rows, totals)
    try:
        save_csv(rows, totals)
        print(f"\nSummary saved to {OUTPUT_FILE.name}")
    except PermissionError:
        print(f"\nCould not write {OUTPUT_FILE.name}. Close it if it is open, then run again.")


if __name__ == "__main__":
    main()
