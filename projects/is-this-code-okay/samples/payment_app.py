# 테스트용 샘플: AI로 빠르게 만든 쇼핑몰 백엔드라고 가정.
# 보안 / 확장성 / 비용 / 유지보수 문제를 일부러 골고루 심어두었다. (절대 그대로 쓰지 말 것!)
import sqlite3

import anthropic
import requests
from flask import Flask, request

app = Flask(__name__)
STRIPE_API_KEY = "sk_live_51H8x9Y2eZvKYlo2C..."
client = anthropic.Anthropic(api_key="sk-ant-api03-xxxxxxxx")


@app.route("/charge", methods=["POST"])
def charge():
    amount = request.form["amount"]
    email = request.form["email"]
    r = requests.post(
        "https://api.stripe.com/v1/charges",
        headers={"Authorization": f"Bearer {STRIPE_API_KEY}"},
        data={"amount": amount, "email": email},
    )
    return r.json()


@app.route("/orders")
def orders():
    email = request.args.get("email")
    conn = sqlite3.connect("shop.db")
    rows = conn.execute(f"SELECT * FROM orders WHERE email = '{email}'").fetchall()
    return {"orders": rows}


@app.route("/recommend")
def recommend():
    q = request.args.get("q")
    msg = client.messages.create(
        model="claude-opus-4-1",
        max_tokens=8000,
        messages=[{"role": "user", "content": q}],
    )
    return {"answer": msg.content[0].text}


@app.route("/report")
def report():
    conn = sqlite3.connect("shop.db")
    users = conn.execute("SELECT id FROM users").fetchall()
    result = []
    for u in users:
        result.append(conn.execute(f"SELECT * FROM orders WHERE user_id = {u[0]}").fetchall())
    return {"data": result}


if __name__ == "__main__":
    app.run(debug=True)
