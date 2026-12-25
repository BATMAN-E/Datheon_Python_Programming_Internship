# Datheon Python Programming Internship

**Intern:** Eusha Mohammad Khan  
**Application ID:** DT-2026-VW0OE

Three console programs written in Python 3. Only the standard library is required.

| Task | Folder | Run from the folder |
|---|---|---|
| Hangman game | `task1_hangman` | `python hangman.py` |
| Portfolio tracker | `task2_portfolio_tracker` | `python portfolio.py` |
| File organizer | `task3_file_organizer` | `python organizer.py <folder>` |

## 1. Hangman
- Random word of 4 or more letters from `new_words.txt`
- 6 wrong guesses, with ASCII gallows art
- Repeated guesses are not penalized
- Victory and game-over screens

## 2. Portfolio Tracker
- Enter ticker, buy price and share quantity
- Repeat purchases of a ticker are averaged
- Shows invested capital, market value and gain/loss per holding
- Saves `portfolio_summary.csv` (replaced on each run)
- Live prices are optional (`pip install yfinance`); without them you type the current price
- `constituents.csv` is the S&P 500 list from [datasets/s-and-p-500-companies](https://github.com/datasets/s-and-p-500-companies)

The included `portfolio_summary.csv` is sample output made with example prices, not market data.

## 3. File Organizer
- Sorts files into `Documents`, `Images`, `Videos`, `Archives` and `Code`
- Never overwrites: duplicates become `name (1).ext`
- Handles permission errors and writes `organizer.log`
- Preview first with `python organizer.py <folder> --dry-run`
