# Daily Expense Tracker

A simple command-line application in Python to record and analyse daily expenses. Data is stored in a CSV file, so it stays saved between runs.

## Features
- Add an expense (date, category, description, amount)
- View all expenses with a running total
- View expenses by date or by category
- Monthly summary with category-wise totals and percentages
- Delete an expense by ID
- Input validation and error handling

## Concepts Used
- List and Dictionary (each expense is a dictionary stored in a list)
- Functions
- File handling (CSV)
- Exception handling (`try`, `except`, custom exception)

## Requirements
- Python 3.8 or above
- No external libraries

## How to Run
```bash
git clone <your-repo-link>
cd Daily-Expense-Tracker
python expense_tracker.py
```

## Menu
```
1. Add expense
2. View all expenses
3. View expenses by date
4. View expenses by category
5. Monthly summary
6. Delete expense
7. Exit
```

## Sample Output
```
Summary for 2026-12
----------------------------------------
Shopping             799.00  (39.9%)
Bills                299.00  (14.9%)
Entertainment        250.00  (12.5%)
...
```

## Project Structure
```
Daily-Expense-Tracker/
├── expense_tracker.py   # main program
├── expenses.csv         # sample data (auto-updated)
├── requirements.txt
├── .gitignore
└── README.md
```

## Possible Improvements
- Monthly budget limit with alerts
- Charts using matplotlib
- Export report to PDF

## Author
Niharika
