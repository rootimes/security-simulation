import csv
import os
from datetime import datetime, timezone

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

LOG_PATH = os.path.join(os.path.dirname(__file__), "events.csv")
LOG_FIELDS = ["timestamp", "event", "ip", "user_agent", "email", "password_entered", "password_length"]


def log_event(event, email="", password_length=0):
    is_new = not os.path.exists(LOG_PATH)
    with open(LOG_PATH, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "ip": request.headers.get("X-Forwarded-For", request.remote_addr),
            "user_agent": request.headers.get("User-Agent", ""),
            "email": email,
            "password_entered": bool(password_length),
            "password_length": password_length,
        })


@app.route("/")
def login():
    log_event("page_view")
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def submit():
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    log_event("submit", email=email, password_length=len(password))
    return redirect(url_for("education"))


@app.route("/education")
def education():
    return render_template("education.html")


def demo():
    with app.test_client() as c:
        r1 = c.get("/")
        assert r1.status_code == 200
        r2 = c.post("/login", data={"email": "test@example.com", "password": "test"})
        assert r2.status_code == 302
        r3 = c.get("/education")
        assert r3.status_code == 200
    assert os.path.exists(LOG_PATH)
    with open(LOG_PATH) as f:
        rows = list(csv.DictReader(f))
    assert any(row["event"] == "submit" and row["email"] == "test@example.com"
               and row["password_entered"] == "True" and row["password_length"] == "7"
               for row in rows)
    assert not any("test" in "".join(row.values()) for row in rows)
    print("demo ok:", len(rows), "events logged, no raw password stored")


if __name__ == "__main__":
    import sys
    if "--demo" in sys.argv:
        demo()
    else:
        app.run(debug=True, port=5000)
