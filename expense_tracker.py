
import mysql.connector
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("MYSQL_PASSWORD"),
    database="expense_tracker"
)

cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    amount DECIMAL(10,2),
    category VARCHAR(50),
    expense_date DATE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS budget (
    id INT AUTO_INCREMENT PRIMARY KEY,
    monthly_limit DECIMAL(10,2)
)
""")

db.commit()


def load_expenses():
    cursor.execute("SELECT * FROM expenses ORDER BY id")
    records = cursor.fetchall()

    expenses = []

    for row in records:
        expenses.append({
            "id": row[0],
            "name": row[1],
            "amount": float(row[2]),
            "category": row[3],
            "date": str(row[4])
        })

    return expenses


def load_budget():
    cursor.execute("SELECT monthly_limit FROM budget ORDER BY id DESC LIMIT 1")
    result = cursor.fetchone()

    if result:
        return float(result[0])

    return 0


def add_expense():
    name = input("Enter expense name: ")

    try:
        amount = float(input("Enter amount: "))

        if amount <= 0:
            print("Amount must be greater than zero!")
            return

    except ValueError:
        print("Invalid amount!")
        return

    category = input("Enter category: ")
    date = datetime.now().strftime("%Y-%m-%d")

    cursor.execute(
        "INSERT INTO expenses (name, amount, category, expense_date) VALUES (%s, %s, %s, %s)",
        (name, amount, category, date)
    )

    db.commit()

    print("Expense added successfully!")

    current_month = datetime.now().strftime("%Y-%m")
    cursor.execute(
        "SELECT SUM(amount) FROM expenses WHERE DATE_FORMAT(expense_date, '%Y-%m') = %s",
        (current_month,)
    )

    monthly_total = float(cursor.fetchone()[0] or 0)
    budget = load_budget()

    if budget > 0 and monthly_total > budget:
        print("WARNING! Monthly budget exceeded!")


def view_expenses():
    expenses = load_expenses()

    print("\n===== YOUR EXPENSES =====")

    if not expenses:
        print("No expenses found!")
        return

    for i, expense in enumerate(expenses, start=1):
        print("\nExpense No:", i)
        print("Name:", expense["name"])
        print("Amount:", expense["amount"])
        print("Category:", expense["category"])
        print("Date:", expense["date"])


def total_expenses():
    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = float(cursor.fetchone()[0] or 0)

    print("\nTotal Expenses:", total)


def category_report():
    cursor.execute(
        "SELECT category, SUM(amount) FROM expenses GROUP BY category"
    )

    records = cursor.fetchall()

    print("\n===== CATEGORY-WISE REPORT =====")

    if not records:
        print("No expenses found!")
        return

    for category, amount in records:
        print(category, ":", float(amount))


def search_expense():
    name = input("Enter expense name to search: ").lower()

    cursor.execute(
        "SELECT * FROM expenses WHERE LOWER(name) LIKE %s",
        ("%" + name + "%",)
    )

    records = cursor.fetchall()

    if records:
        for row in records:
            print(row)
    else:
        print("Expense not found!")


def delete_expense():
    expenses = load_expenses()
    view_expenses()

    if not expenses:
        return

    try:
        number = int(input("\nEnter expense number to delete: "))

        if 1 <= number <= len(expenses):
            expense_id = expenses[number - 1]["id"]

            cursor.execute(
                "DELETE FROM expenses WHERE id = %s",
                (expense_id,)
            )

            db.commit()
            print("Expense deleted successfully!")

        else:
            print("Invalid expense number!")

    except ValueError:
        print("Enter a valid number!")


def edit_expense():
    expenses = load_expenses()
    view_expenses()

    if not expenses:
        return

    try:
        number = int(input("\nEnter expense number to edit: "))

        if 1 <= number <= len(expenses):
            expense = expenses[number - 1]
            expense_id = expense["id"]

            print("1. Edit Name")
            print("2. Edit Amount")
            print("3. Edit Category")

            choice = input("Enter your choice: ")

            if choice == "1":
                value = input("Enter new name: ")
                cursor.execute(
                    "UPDATE expenses SET name = %s WHERE id = %s",
                    (value, expense_id)
                )

            elif choice == "2":
                try:
                    value = float(input("Enter new amount: "))

                    if value <= 0:
                        print("Amount must be greater than zero!")
                        return

                    cursor.execute(
                        "UPDATE expenses SET amount = %s WHERE id = %s",
                        (value, expense_id)
                    )

                except ValueError:
                    print("Invalid amount!")
                    return

            elif choice == "3":
                value = input("Enter new category: ")
                cursor.execute(
                    "UPDATE expenses SET category = %s WHERE id = %s",
                    (value, expense_id)
                )

            else:
                print("Invalid choice!")
                return

            db.commit()
            print("Expense updated successfully!")

        else:
            print("Invalid expense number!")

    except ValueError:
        print("Enter a valid number!")


def date_wise_report():
    date = input("Enter date (YYYY-MM-DD): ")

    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format!")
        return

    cursor.execute(
        "SELECT * FROM expenses WHERE expense_date = %s",
        (date,)
    )

    records = cursor.fetchall()

    print("\n===== DATE-WISE REPORT =====")

    if records:
        total = 0

        for row in records:
            print(row)
            total += float(row[2])

        print("Total for", date, ":", total)

    else:
        print("No expenses found for this date!")


def monthly_report():
    month = input("Enter month (YYYY-MM): ")

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month format!")
        return

    cursor.execute(
        "SELECT * FROM expenses WHERE DATE_FORMAT(expense_date, '%Y-%m') = %s",
        (month,)
    )

    records = cursor.fetchall()

    print("\n===== MONTHLY EXPENSE REPORT =====")

    if records:
        total = 0

        for row in records:
            print(row)
            total += float(row[2])

        print("Total expenses for", month, ":", total)

    else:
        print("No expenses found for this month!")


def set_budget():
    try:
        amount = float(input("Enter monthly budget: "))

        if amount <= 0:
            print("Budget must be greater than zero!")
            return

        cursor.execute("DELETE FROM budget")

        cursor.execute(
            "INSERT INTO budget (monthly_limit) VALUES (%s)",
            (amount,)
        )

        db.commit()
        print("Monthly budget set successfully!")

    except ValueError:
        print("Invalid budget amount!")


def budget_status():
    budget = load_budget()
    current_month = datetime.now().strftime("%Y-%m")

    cursor.execute(
        "SELECT SUM(amount) FROM expenses WHERE DATE_FORMAT(expense_date, '%Y-%m') = %s",
        (current_month,)
    )

    total = float(cursor.fetchone()[0] or 0)

    print("\n===== MONTHLY BUDGET STATUS =====")
    print("Monthly Budget:", budget)
    print("Current Month Expenses:", total)

    if budget <= 0:
        print("Please set your budget first!")

    elif total > budget:
        print("Warning! Monthly budget exceeded!")

    else:
        print("Remaining Budget:", budget - total)


print("================================")
print("   SMART PERSONAL EXPENSE TRACKER")
print("================================")
print("Welcome to Expense Tracker!")

try:
    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Total Expenses")
        print("4. Category-wise Report")
        print("5. Search Expense")
        print("6. Delete Expense")
        print("7. Edit Expense")
        print("8. Date-wise Tracking")
        print("9. Monthly Expense Report")
        print("10. Set Monthly Budget")
        print("11. Budget Status")
        print("12. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            total_expenses()
        elif choice == "4":
            category_report()
        elif choice == "5":
            search_expense()
        elif choice == "6":
            delete_expense()
        elif choice == "7":
            edit_expense()
        elif choice == "8":
            date_wise_report()
        elif choice == "9":
            monthly_report()
        elif choice == "10":
            set_budget()
        elif choice == "11":
            budget_status()
        elif choice == "12":
            print("Thank you for using Smart Personal Expense Tracker!")
            break
        else:
            print("Invalid choice! Try again.")

finally:
    cursor.close()
    db.close()
