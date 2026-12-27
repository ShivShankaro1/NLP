from flask import Flask, request, jsonify, render_template
import webbrowser
import os
import re
import threading  # for opening browser after server starts

try:
    import openai
except Exception:
    openai = None

app = Flask(__name__, static_folder="static", template_folder="templates")

# Optional OpenAI API key (if available)
OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
if openai and OPENAI_KEY:
    openai.api_key = OPENAI_KEY


# --------------------------
# Simple fallback logic
# --------------------------
def rule_based_to_sql(prompt: str) -> str:
    """Very simple natural language to SQL converter for demo."""
    p = prompt.lower().strip()

    if "above age" in p or "greater than age" in p:
        m = re.search(r"age (\d+)", p)
        if m:
            return f"SELECT * FROM users WHERE age > {m.group(1)};"

    if "count users" in p or "number of users" in p:
        return "SELECT COUNT(*) FROM users;"

    if "orders for" in p:
        m = re.search(r"orders for (\w+)", p)
        if m:
            return f"SELECT * FROM orders WHERE username = '{m.group(1)}';"

    return "-- Could not automatically convert. Try phrasing like: 'Show me all users above age 25'."


def rule_based_to_python(prompt: str) -> str:
    """Very simple natural language to Python converter for demo."""
    p = prompt.lower().strip()

    if "read csv" in p:
        return (
            "import pandas as pd\n\n"
            "df = pd.read_csv('yourfile.csv')\n"
            "print(df.head())\n"
        )

    if "connect to mysql" in p or "mysql" in p:
        return (
            "import mysql.connector\n\n"
            "conn = mysql.connector.connect(\n"
            "    host='localhost', user='youruser', password='yourpass', database='yourdb'\n"
            ")\n"
            "cur = conn.cursor()\n"
            "cur.execute('SELECT 1')\n"
            "print(cur.fetchall())\n"
        )

    return "# Could not convert automatically. Try clearer wording."


# --------------------------
# OpenAI conversion
# --------------------------
def openai_convert(prompt: str, target: str) -> str:
    """Uses OpenAI API if available to convert natural language to SQL or Python."""
    if not openai:
        return "-- OpenAI not installed."
    if not OPENAI_KEY:
        return "-- OPENAI_API_KEY not set."

    system_msg = (
        f"You are an assistant that converts natural language into {target.upper()} code. "
        "Return only the code, no explanations."
    )
    messages = [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": prompt},
    ]

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.0,
            max_tokens=500,
        )
        result = response.choices[0].message.content.strip()
        result = re.sub(r"^```(?:sql|python)?\s*", "", result)
        result = re.sub(r"\s*```$", "", result)
        return result
    except Exception as e:
        return f"-- OpenAI API error: {e}"


# --------------------------
# Flask Routes
# --------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/convert", methods=["POST"])
def convert():
    data = request.json or {}
    prompt = data.get("prompt", "").strip()
    target = (data.get("target") or "sql").lower()

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    if OPENAI_KEY and openai:
        code = openai_convert(prompt, target)
    else:
        code = rule_based_to_sql(prompt) if target == "sql" else rule_based_to_python(prompt)

    return jsonify({"code": code, "target": target})


# --------------------------
# Auto-open Browser
# --------------------------
def open_browser():
    """Automatically open Chrome or default browser once Flask starts."""
    url = "http://127.0.0.1:5000/"
    try:
        # Preferred Chrome paths
        chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe"
        if not os.path.exists(chrome_path):
            chrome_path = "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"

        if os.path.exists(chrome_path):
            webbrowser.register("chrome", None, webbrowser.BackgroundBrowser(chrome_path))
            webbrowser.get("chrome").open_new(url)
        else:
            # fallback to system default browser
            webbrowser.open(url)
    except Exception as e:
        print(f"Warning: Could not open browser automatically ({e})")


# --------------------------
# Run Flask app
# --------------------------
if __name__ == "__main__":
    print("Server running at http://127.0.0.1:5000/ ...")
    # Open the browser after small delay so server starts first
    threading.Timer(1.5, open_browser).start()
    app.run(debug=True)
