"""
Daily Expense Tracker
A command-line application to record, view and analyse daily expenses.

Concepts used: List, Dictionary, Functions, File Handling (CSV), Exception Handling
"""

import csv
import os
from datetime import datetime

DATA_FILE = "expenses.csv"
FIELDS = ["id", "date", "category", "description", "amount"]
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Health", "Entertainment", "Education", "Other"]
DATE_FORMAT = "%Y-%m-%d"


class InvalidInputError(Exception):
    """Raised when the user enters invalid data."""


# ---------------------------------------------------------------- file handling
def load_expenses():
    """Read all expenses from the CSV file into a list of dictionaries."""
    expenses = []
    try:
        with open(DATA_FILE, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                try:
                    row["id"] = int(row["id"])
                    row["amount"] = float(row["amount"])
                    expenses.append(row)
                except (ValueError, KeyError):
                    print(f"Skipping corrupted row: {row}")
    except FileNotFoundError:
        print("No data file found. Starting with an empty expense list.")
    except PermissionError:
        print(f"Permission denied while reading {DATA_FILE}.")
    return expenses


def save_expenses(expenses):
    """Write the list of expense dictionaries back to the CSV file."""
    try:
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(expenses)
    except PermissionError:
        print(f"Permission denied while saving to {DATA_FILE}.")
    except OSError as error:
        print(f"Could not save data: {error}")


# ---------------------------------------------------------------- input helpers
def get_date(prompt):
    """Ask for a date (YYYY-MM-DD). Press Enter to use today's date."""
    value = input(prompt).strip()
    if value == "":
        return datetime.now().strftime(DATE_FORMAT)
    try:
        return datetime.strptime(value, DATE_FORMAT).strftime(DATE_FORMAT)
    except ValueError:
        raise InvalidInputError("Date must be in YYYY-MM-DD format.")


def get_amount(prompt):
    """Ask for a positive amount."""
    try:
        amount = float(input(prompt))
    except ValueError:
        raise InvalidInputError("Amount must be a number.")
    if amount <= 0:
        raise InvalidInputError("Amount must be greater than zero.")
    return round(amount, 2)


def get_category():
    """Show category list and return the chosen category."""
    print("\nCategories:")
    for number, name in enumerate(CATEGORIES, start=1):
        print(f"  {number}. {name}")
    try:
        choice = int(input("Choose category number: "))
        return CATEGORIES[choice - 1]
    except (ValueError, IndexError):
        raise InvalidInputError(f"Choose a number between 1 and {len(CATEGORIES)}.")


def next_id(expenses):
    return max((e["id"] for e in expenses), default=0) + 1


# ---------------------------------------------------------------- features
def add_expense(expenses):
    date = get_date("Date (YYYY-MM-DD, Enter for today): ")
    category = get_category()
    description = input("Description: ").strip() or "-"
    amount = get_amount("Amount: ")

    expenses.append({
        "id": next_id(expenses),
        "date": date,
        "category": category,
        "description": description,
        "amount": amount,
    })
    save_expenses(expenses)
    print("Expense added successfully.")


def print_table(records):
    if not records:
        print("No expenses found.")
        return
    print(f"\n{'ID':<5}{'Date':<12}{'Category':<15}{'Description':<25}{'Amount':>10}")
    print("-" * 67)
    for e in records:
        print(f"{e['id']:<5}{e['date']:<12}{e['category']:<15}{e['description'][:24]:<25}{e['amount']:>10.2f}")
    print("-" * 67)
    print(f"{'Total':<57}{sum(e['amount'] for e in records):>10.2f}")


def view_all(expenses):
    print_table(sorted(expenses, key=lambda e: (e["date"], e["id"])))


def view_by_date(expenses):
    date = get_date("Enter date (YYYY-MM-DD, Enter for today): ")
    print_table([e for e in expenses if e["date"] == date])


def view_by_category(expenses):
    category = get_category()
    print_table([e for e in expenses if e["category"] == category])


def monthly_summary(expenses):
    month = input("Enter month (YYYY-MM, Enter for current month): ").strip()
    if month == "":
        month = datetime.now().strftime("%Y-%m")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        raise InvalidInputError("Month must be in YYYY-MM format.")

    totals = {}  # dictionary: category -> total spent
    for e in expenses:
        if e["date"].startswith(month):
            totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]

    if not totals:
        print(f"No expenses recorded for {month}.")
        return

    grand_total = sum(totals.values())
    print(f"\nSummary for {month}")
    print("-" * 40)
    for category, amount in sorted(totals.items(), key=lambda item: item[1], reverse=True):
        print(f"{category:<18}{amount:>10.2f}  ({amount / grand_total * 100:.1f}%)")
    print("-" * 40)
    print(f"{'Total':<18}{grand_total:>10.2f}")
    top = max(totals, key=totals.get)
    print(f"Highest spending category: {top}")


def delete_expense(expenses):
    try:
        expense_id = int(input("Enter ID of expense to delete: "))
    except ValueError:
        raise InvalidInputError("ID must be a whole number.")
    for e in expenses:
        if e["id"] == expense_id:
            expenses.remove(e)
            save_expenses(expenses)
            print("Expense deleted.")
            return
    print("No expense found with that ID.")


# ---------------------------------------------------------------- main menu
def show_menu():
    print("\n========== DAILY EXPENSE TRACKER ==========")
    print("1. Add expense")
    print("2. View all expenses")
    print("3. View expenses by date")
    print("4. View expenses by category")
    print("5. Monthly summary")
    print("6. Delete expense")
    print("7. Exit")


def main():
    expenses = load_expenses()
    actions = {
        "1": add_expense,
        "2": view_all,
        "3": view_by_date,
        "4": view_by_category,
        "5": monthly_summary,
        "6": delete_expense,
    }

    while True:
        show_menu()
        choice = input("Enter your choice (1-7): ").strip()
        if choice == "7":
            print("Goodbye! Your expenses are saved.")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid choice. Please enter a number from 1 to 7.")
            continue
        try:
            action(expenses)
        except InvalidInputError as error:
            print(f"Invalid input: {error}")
        except (KeyboardInterrupt, EOFError):
            print("\nOperation cancelled.")
        except Exception as error:  # last-resort safety net
            print(f"Unexpected error: {error}")


if __name__ == "__main__":
    main()
