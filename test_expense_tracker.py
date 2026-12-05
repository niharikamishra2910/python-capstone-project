"""
Unit tests for the Daily Expense Tracker.

Run with:
    python -m unittest test_expense_tracker -v
"""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from unittest.mock import patch

import expense_tracker as et


def sample_expenses():
    return [
        {"id": 1, "date": "2026-12-01", "category": "Food", "description": "Lunch", "amount": 100.0},
        {"id": 2, "date": "2026-12-01", "category": "Travel", "description": "Metro", "amount": 40.0},
        {"id": 3, "date": "2026-12-02", "category": "Food", "description": "Dinner", "amount": 160.0},
        {"id": 4, "date": "2026-11-15", "category": "Bills", "description": "Recharge", "amount": 299.0},
    ]


class TempFileTestCase(unittest.TestCase):
    """Points the program at a temporary CSV so real data is never touched."""

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
        self.tmp.close()
        os.remove(self.tmp.name)  # start with no file
        patcher = patch.object(et, "DATA_FILE", self.tmp.name)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(lambda: os.path.exists(self.tmp.name) and os.remove(self.tmp.name))

    def run_and_capture(self, func, *args):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            func(*args)
        return buffer.getvalue()


class TestFileHandling(TempFileTestCase):
    def test_load_missing_file_returns_empty_list(self):
        output = self.run_and_capture(lambda: self.assertEqual(et.load_expenses(), []))
        self.assertIn("No data file found", output)

    def test_save_and_load_round_trip(self):
        data = sample_expenses()
        et.save_expenses(data)
        loaded = et.load_expenses()
        self.assertEqual(len(loaded), 4)
        self.assertEqual(loaded[0]["category"], "Food")
        self.assertEqual(loaded[2]["amount"], 160.0)
        self.assertIsInstance(loaded[0]["id"], int)

    def test_corrupted_row_is_skipped(self):
        with open(et.DATA_FILE, "w", encoding="utf-8") as f:
            f.write("id,date,category,description,amount\n")
            f.write("1,2026-12-01,Food,Lunch,100\n")
            f.write("abc,2026-12-01,Food,Bad row,xyz\n")
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            loaded = et.load_expenses()
        self.assertEqual(len(loaded), 1)
        self.assertIn("Skipping corrupted row", buffer.getvalue())


class TestInputHelpers(unittest.TestCase):
    def test_get_amount_valid(self):
        with patch("builtins.input", return_value="250.456"):
            self.assertEqual(et.get_amount("Amount: "), 250.46)

    def test_get_amount_not_a_number(self):
        with patch("builtins.input", return_value="abc"):
            with self.assertRaises(et.InvalidInputError):
                et.get_amount("Amount: ")

    def test_get_amount_zero_or_negative(self):
        for value in ("0", "-50"):
            with patch("builtins.input", return_value=value):
                with self.assertRaises(et.InvalidInputError):
                    et.get_amount("Amount: ")

    def test_get_date_valid(self):
        with patch("builtins.input", return_value="2026-12-05"):
            self.assertEqual(et.get_date("Date: "), "2026-12-05")

    def test_get_date_empty_uses_today(self):
        with patch("builtins.input", return_value=""):
            self.assertEqual(et.get_date("Date: "), datetime.now().strftime("%Y-%m-%d"))

    def test_get_date_invalid(self):
        for value in ("05-12-2026", "2026-13-40", "hello"):
            with patch("builtins.input", return_value=value):
                with self.assertRaises(et.InvalidInputError):
                    et.get_date("Date: ")

    def test_get_category_valid(self):
        with patch("builtins.input", return_value="2"), redirect_stdout(io.StringIO()):
            self.assertEqual(et.get_category(), "Travel")

    def test_get_category_invalid(self):
        for value in ("0", "99", "abc"):
            with patch("builtins.input", return_value=value), redirect_stdout(io.StringIO()):
                with self.assertRaises(et.InvalidInputError):
                    et.get_category()

    def test_next_id(self):
        self.assertEqual(et.next_id([]), 1)
        self.assertEqual(et.next_id(sample_expenses()), 5)


class TestFeatures(TempFileTestCase):
    def test_add_expense(self):
        expenses = []
        inputs = ["2026-12-05", "1", "Tea", "20"]  # date, category (Food), description, amount
        with patch("builtins.input", side_effect=inputs):
            self.run_and_capture(et.add_expense, expenses)
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["category"], "Food")
        self.assertEqual(expenses[0]["amount"], 20.0)
        self.assertEqual(expenses[0]["id"], 1)
        self.assertEqual(len(et.load_expenses()), 1)  # saved to file

    def test_add_expense_invalid_amount_adds_nothing(self):
        expenses = []
        inputs = ["2026-12-05", "1", "Tea", "-5"]
        with patch("builtins.input", side_effect=inputs):
            with self.assertRaises(et.InvalidInputError):
                self.run_and_capture(et.add_expense, expenses)
        self.assertEqual(expenses, [])

    def test_delete_expense_existing(self):
        expenses = sample_expenses()
        et.save_expenses(expenses)
        with patch("builtins.input", return_value="2"):
            output = self.run_and_capture(et.delete_expense, expenses)
        self.assertIn("Expense deleted", output)
        self.assertEqual(len(expenses), 3)
        self.assertNotIn(2, [e["id"] for e in expenses])

    def test_delete_expense_missing_id(self):
        expenses = sample_expenses()
        with patch("builtins.input", return_value="99"):
            output = self.run_and_capture(et.delete_expense, expenses)
        self.assertIn("No expense found", output)
        self.assertEqual(len(expenses), 4)

    def test_delete_expense_non_numeric_id(self):
        with patch("builtins.input", return_value="abc"):
            with self.assertRaises(et.InvalidInputError):
                et.delete_expense(sample_expenses())

    def test_view_by_date(self):
        with patch("builtins.input", return_value="2026-12-01"):
            output = self.run_and_capture(et.view_by_date, sample_expenses())
        self.assertIn("Lunch", output)
        self.assertIn("Metro", output)
        self.assertNotIn("Dinner", output)
        self.assertIn("140.00", output)

    def test_view_by_category(self):
        with patch("builtins.input", return_value="1"):  # Food
            output = self.run_and_capture(et.view_by_category, sample_expenses())
        self.assertIn("Lunch", output)
        self.assertIn("Dinner", output)
        self.assertNotIn("Metro", output)
        self.assertIn("260.00", output)

    def test_view_all_empty(self):
        output = self.run_and_capture(et.view_all, [])
        self.assertIn("No expenses found", output)

    def test_monthly_summary(self):
        with patch("builtins.input", return_value="2026-12"):
            output = self.run_and_capture(et.monthly_summary, sample_expenses())
        self.assertIn("Food", output)
        self.assertIn("260.00", output)
        self.assertIn("300.00", output)  # grand total for December
        self.assertIn("Highest spending category: Food", output)
        self.assertNotIn("Bills", output)  # November expense excluded

    def test_monthly_summary_no_data(self):
        with patch("builtins.input", return_value="2020-01"):
            output = self.run_and_capture(et.monthly_summary, sample_expenses())
        self.assertIn("No expenses recorded", output)

    def test_monthly_summary_invalid_month(self):
        with patch("builtins.input", return_value="December"):
            with self.assertRaises(et.InvalidInputError):
                et.monthly_summary(sample_expenses())


class TestMainMenu(TempFileTestCase):
    def test_exit(self):
        with patch("builtins.input", return_value="7"):
            output = self.run_and_capture(et.main)
        self.assertIn("Goodbye", output)

    def test_invalid_menu_choice_then_exit(self):
        with patch("builtins.input", side_effect=["9", "7"]):
            output = self.run_and_capture(et.main)
        self.assertIn("Invalid choice", output)

    def test_invalid_input_does_not_crash_program(self):
        # choose "1" (add), give a bad date, then exit
        with patch("builtins.input", side_effect=["1", "wrong-date", "7"]):
            output = self.run_and_capture(et.main)
        self.assertIn("Invalid input", output)
        self.assertIn("Goodbye", output)


if __name__ == "__main__":
    unittest.main()
