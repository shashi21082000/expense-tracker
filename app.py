from flask import Flask, render_template, request, redirect
from collections import defaultdict
import mysql.connector
import os

app = Flask(__name__)

# 🔗 MySQL Connection (from ENV variables)
conn = mysql.connector.connect(
    host=os.environ.get("MYSQLHOST"),
    user=os.environ.get("MYSQLUSER"),
    password=os.environ.get("MYSQLPASSWORD"),
    database=os.environ.get("MYSQLDATABASE"),
    port=int(os.environ.get("MYSQLPORT"))
)

cursor = conn.cursor(dictionary=True)

# 💰 Salary Data
SALARY = {
    "Shashikant": 38000,
    "Komal": 72000
}

# 📊 Insights Function
def generate_insights(category_data, person_data, total_income, total_expense):
    insights = []

    savings = total_income - total_expense
    savings_percent = (savings / total_income) * 100 if total_income else 0

    if savings_percent < 20:
        insights.append("🔴 Low savings! Try reducing expenses.")
    else:
        insights.append("🟢 Good savings rate.")

    for person in SALARY:
        spent = person_data.get(person, 0)
        salary = SALARY[person]
        percent = (spent / salary) * 100 if salary else 0

        if percent > 80:
            insights.append(f"🔴 {person} overspending.")
        elif percent > 60:
            insights.append(f"🟡 {person} spending high.")
        else:
            insights.append(f"🟢 {person} under control.")

    if category_data:
        top = max(category_data, key=category_data.get)
        insights.append(f"📊 Highest category: {top}")

    emi = category_data.get("EMI", 0)
    if emi > 0:
        emi_percent = (emi / total_income) * 100
        if emi_percent > 40:
            insights.append("🔴 EMI too high!")
        elif emi_percent > 25:
            insights.append("🟡 EMI moderate.")
        else:
            insights.append("🟢 EMI safe.")

    return insights

# 🏠 Home Route
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        data = (
            request.form["date"],
            request.form["name"],
            request.form["type"],
            request.form["category"],
            request.form["item"],
            float(request.form["amount"])
        )

        cursor.execute("""
            INSERT INTO expenses (date, name, type, category, item, amount)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, data)

        conn.commit()
        return redirect("/")

    cursor.execute("SELECT * FROM expenses")
    expenses = cursor.fetchall()

    return render_template("index.html", expenses=expenses)

# 📊 Dashboard Route
@app.route("/dashboard")
def dashboard():
    cursor.execute("SELECT * FROM expenses")
    expenses = cursor.fetchall()

    category_data = defaultdict(float)
    person_data = defaultdict(float)

    for exp in expenses:
        category_data[exp["category"]] += exp["amount"]
        person_data[exp["name"]] += exp["amount"]

    total_income = sum(SALARY.values())
    total_expense = sum(person_data.values())
    savings = total_income - total_expense

    insights = generate_insights(category_data, person_data, total_income, total_expense)

    return render_template(
        "dashboard.html",
        category_data=dict(category_data),
        person_data=dict(person_data),
        total_income=total_income,
        total_expense=total_expense,
        savings=savings,
        insights=insights
    )

# 🚀 Run App (IMPORTANT FOR RENDER)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
