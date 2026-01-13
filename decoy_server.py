from flask import Flask, request
from datetime import datetime

app = Flask(__name__)

LOG = "logs.txt"

def log(event, level, endpoint, ip):
    with open(LOG, "a") as f:
        f.write(f"{datetime.now()} | {level} | {endpoint} | {ip} | {event}\n")

# -------- Layer 1 : Application Decoys --------

@app.route("/admin")
@app.route("/backup")
@app.route("/config")
@app.route("/internal-dashboard")
def app_decoy():
    ip = request.remote_addr
    endpoint = request.path
    log("APP_DECOY_HIT", "MEDIUM", endpoint, ip)
    return "Unauthorized Access"

# -------- Layer 2 : API Decoys --------

@app.route("/api/admin", methods=["GET","POST"])
@app.route("/api/token", methods=["GET","POST"])
@app.route("/api/export", methods=["GET","POST"])
@app.route("/api/internal", methods=["GET","POST"])
def api_decoy():
    ip = request.remote_addr
    endpoint = request.path
    payload = request.get_data(as_text=True)
    log(f"API_DECOY_HIT | Payload: {payload}", "HIGH", endpoint, ip)
    return "API Access Denied"

# -------- Layer 3 : Credential Decoys --------

@app.route("/login", methods=["POST"])
def fake_login():
    ip = request.remote_addr
    user = request.form.get("username")
    log(f"CREDENTIAL_TRAP | user={user}", "CRITICAL", "/login", ip)
    return "Invalid credentials"

@app.route("/fake-key")
def fake_key():
    ip = request.remote_addr
    log("FAKE_KEY_ACCESSED", "CRITICAL", "/fake-key", ip)
    return "Access Key Revoked"

# -------- Start Server --------

app.run(host="0.0.0.0", port=6000, debug=True)
