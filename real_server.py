from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Welcome to Company Portal"

@app.route("/dashboard")
def dashboard():
    return "Employee Dashboard"

app.run(host="0.0.0.0", port=5001, debug=True)

