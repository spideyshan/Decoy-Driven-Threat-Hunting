from flask import Flask, request
from datetime import datetime

app = Flask(__name__)

@app.route("/admin")
def fake_admin():
    ip = request.remote_addr
    with open("logs.txt","a") as f:
        f.write(f"DECOY HIT | {ip} | /admin | {datetime.now()}\n")
    return "Admin Panel"

@app.route("/secret-api")
def secret_api():
    ip = request.remote_addr
    with open("logs.txt","a") as f:
        f.write(f"DECOY HIT | {ip} | /secret-api | {datetime.now()}\n")
    return "API Access Denied"

app.run(host="0.0.0.0", port=6000, debug=True)
