"""
Unified Server - Combined TechCorp Portal with Hidden Decoys
============================================================
This server combines the legitimate TechCorp portal with hidden honeypot 
endpoints on a single port. Attackers accessing decoy routes are logged
while normal users access the real application seamlessly.

Port: 5000 (single entry point)
- Real routes: /, /dashboard, /signin, /signup, etc.
- Decoy routes: /admin, /.env, /phpmyadmin, etc. (hidden traps)
"""

from flask import Flask, render_template_string, request, redirect, session
from datetime import datetime
import secrets
import json
import random
import string

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# ============================================================
#                    LOGGING & UTILITIES
# ============================================================

LOG_FILE = "logs.txt"

def log_decoy(event, level, endpoint, ip):
    """Log decoy hit for threat detection"""
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.now()} | {level} | {endpoint} | {ip} | {event}\n")

def generate_fake_token():
    header = ''.join(random.choices(string.ascii_letters + string.digits, k=36))
    payload = ''.join(random.choices(string.ascii_letters + string.digits, k=86))
    signature = ''.join(random.choices(string.ascii_letters + string.digits, k=43))
    return f"eyJ{header}.eyJ{payload}.{signature}"

def generate_fake_api_key():
    prefix = random.choice(["sk_live_", "pk_live_", "api_", "key_"])
    return prefix + ''.join(random.choices(string.ascii_letters + string.digits, k=32))

# ============================================================
#                    USER MANAGEMENT
# ============================================================

users = {
    "john@techcorp.com": {"name": "John Smith", "password": "demo123"},
    "jane@techcorp.com": {"name": "Jane Doe", "password": "demo123"}
}

def get_current_user():
    if "user_email" in session:
        email = session["user_email"]
        if email in users:
            user = users[email]
            initials = "".join([n[0].upper() for n in user["name"].split()[:2]])
            return {"name": user["name"], "email": email, "initials": initials}
    return None

# ============================================================
#                    DECOY HTML TEMPLATES
# ============================================================

DECOY_LOGIN = """
<!DOCTYPE html>
<html><head><title>Admin Login - Corporate Portal</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, sans-serif; background: linear-gradient(135deg, #1a1a2e, #16213e); min-height: 100vh; display: flex; align-items: center; justify-content: center; }
.login-box { background: #fff; padding: 40px; border-radius: 10px; box-shadow: 0 15px 35px rgba(0,0,0,0.3); width: 380px; }
.logo { text-align: center; margin-bottom: 30px; }
.logo h1 { color: #1a1a2e; font-size: 24px; }
input { width: 100%; padding: 12px 15px; margin-bottom: 15px; border: 1px solid #ddd; border-radius: 5px; font-size: 14px; }
button { width: 100%; padding: 12px; background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; border: none; border-radius: 5px; font-size: 16px; cursor: pointer; }
</style></head>
<body><div class="login-box">
<div class="logo"><h1>🏢 Corporate Portal</h1><span>Administrator Access</span></div>
<form method="POST"><input type="text" name="username" placeholder="Username" required>
<input type="password" name="password" placeholder="Password" required>
<button type="submit">Sign In</button></form>
</div></body></html>
"""

PHPMYADMIN_LOGIN = """
<!DOCTYPE html>
<html><head><title>phpMyAdmin</title>
<style>
body { font-family: sans-serif; background: #f3f3f3; padding: 20px; }
.container { max-width: 500px; margin: 50px auto; background: #fff; border: 1px solid #ccc; }
.header { background: #f5f5f5; padding: 10px 15px; border-bottom: 1px solid #ccc; }
.content { padding: 20px; }
.form-group { margin-bottom: 15px; }
.form-group label { display: block; margin-bottom: 5px; color: #333; }
.form-group input, .form-group select { width: 100%; padding: 8px; border: 1px solid #ccc; }
.btn { background: #f5f5f5; border: 1px solid #ccc; padding: 8px 20px; cursor: pointer; }
.server-info { background: #ffffcc; padding: 10px; margin-bottom: 15px; font-size: 12px; }
</style></head>
<body><div class="container">
<div class="header"><span style="font-size:24px;">🐬</span> <strong>phpMyAdmin</strong></div>
<div class="content">
<div class="server-info">Server: <strong>localhost</strong> | MySQL: <strong>8.0.32</strong></div>
<form method="POST">
<div class="form-group"><label>Username:</label><input type="text" name="pma_username"></div>
<div class="form-group"><label>Password:</label><input type="password" name="pma_password"></div>
<div class="form-group"><label>Server:</label><select name="server"><option>MySQL (localhost)</option></select></div>
<button type="submit" class="btn">Go</button>
</form></div></div></body></html>
"""

# ============================================================
#                    REAL PORTAL TEMPLATES
# ============================================================

AUTH_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - TechCorp Portal</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; display: flex; align-items: center; justify-content: center; }
        .auth-container { width: 100%; max-width: 450px; padding: 20px; }
        .auth-box { background: rgba(255,255,255,0.98); border-radius: 24px; padding: 50px 40px; box-shadow: 0 25px 50px rgba(0,0,0,0.25); }
        .logo { text-align: center; margin-bottom: 35px; }
        .logo-icon { font-size: 3rem; margin-bottom: 10px; }
        .logo h1 { color: #333; font-size: 1.8rem; }
        .logo p { color: #666; font-size: 0.95rem; margin-top: 8px; }
        .tabs { display: flex; margin-bottom: 30px; border-radius: 12px; background: #f5f5f5; padding: 5px; }
        .tab { flex: 1; padding: 12px; text-align: center; text-decoration: none; color: #666; font-weight: 600; border-radius: 8px; transition: all 0.3s; }
        .tab.active { background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; }
        .form-group { margin-bottom: 20px; }
        .form-group label { display: block; color: #333; font-weight: 600; margin-bottom: 8px; font-size: 0.9rem; }
        .form-group input { width: 100%; padding: 14px 16px; border: 2px solid #e0e0e0; border-radius: 12px; font-size: 1rem; }
        .form-group input:focus { outline: none; border-color: #667eea; }
        .submit-btn { width: 100%; padding: 16px; background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; border: none; border-radius: 12px; font-size: 1.1rem; font-weight: 600; cursor: pointer; }
        .flash-message { padding: 12px; border-radius: 10px; margin-bottom: 20px; font-size: 0.9rem; }
        .flash-error { background: #ffe6e6; color: #cc0000; }
        .flash-success { background: #e6ffe6; color: #006600; }
        .back-link { position: absolute; top: 30px; left: 30px; color: #fff; text-decoration: none; }
        .checkbox-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; font-size: 0.9rem; }
        .checkbox-row a { color: #667eea; text-decoration: none; }
    </style>
</head>
<body>
    <a href="/" class="back-link">← Back to Home</a>
    <div class="auth-container"><div class="auth-box">
        <div class="logo"><div class="logo-icon">🏢</div><h1>TechCorp</h1><p>{{ subtitle }}</p></div>
        <div class="tabs">
            <a href="/signin" class="tab {{ 'active' if mode == 'signin' else '' }}">Sign In</a>
            <a href="/signup" class="tab {{ 'active' if mode == 'signup' else '' }}">Create Account</a>
        </div>
        {% if error %}<div class="flash-message flash-error">{{ error }}</div>{% endif %}
        {% if success %}<div class="flash-message flash-success">{{ success }}</div>{% endif %}
        {{ form_content | safe }}
    </div></div>
</body></html>
"""

SIGNIN_FORM = """
<form method="POST">
    <div class="form-group"><label>Email Address</label><input type="email" name="email" placeholder="you@company.com" required></div>
    <div class="form-group"><label>Password</label><input type="password" name="password" placeholder="Enter your password" required></div>
    <div class="checkbox-row"><label><input type="checkbox" name="remember"> Remember me</label><a href="#">Forgot password?</a></div>
    <button type="submit" class="submit-btn">Sign In</button>
</form>
"""

SIGNUP_FORM = """
<form method="POST">
    <div class="form-group"><label>Full Name</label><input type="text" name="name" placeholder="John Smith" required></div>
    <div class="form-group"><label>Work Email</label><input type="email" name="email" placeholder="you@company.com" required></div>
    <div class="form-group"><label>Password</label><input type="password" name="password" placeholder="Create a password" required></div>
    <div class="form-group"><label>Confirm Password</label><input type="password" name="confirm_password" placeholder="Confirm password" required></div>
    <button type="submit" class="submit-btn">Create Account</button>
</form>
"""

PORTAL_BASE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - TechCorp Portal</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        nav { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); padding: 15px 40px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.2); }
        .logo { display: flex; align-items: center; gap: 10px; color: #fff; font-size: 1.5rem; font-weight: 700; text-decoration: none; }
        .nav-links { display: flex; gap: 30px; }
        .nav-links a { color: rgba(255,255,255,0.9); text-decoration: none; font-weight: 500; }
        .nav-links a.active { color: #fff; border-bottom: 2px solid #fff; padding-bottom: 5px; }
        .user-menu { display: flex; align-items: center; gap: 15px; color: #fff; }
        .avatar { width: 40px; height: 40px; background: linear-gradient(135deg, #f093fb, #f5576c); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 600; }
        .auth-buttons { display: flex; gap: 12px; }
        .auth-btn { padding: 10px 22px; border-radius: 25px; text-decoration: none; font-weight: 600; }
        .auth-btn.signin { color: #fff; border: 2px solid rgba(255,255,255,0.5); }
        .auth-btn.signup { background: #fff; color: #667eea; }
        .auth-btn.logout { color: #fff; border: 2px solid rgba(255,255,255,0.5); }
        .container { max-width: 1200px; margin: 0 auto; padding: 40px 20px; }
        .hero { text-align: center; color: #fff; padding: 60px 20px; }
        .hero h1 { font-size: 3rem; margin-bottom: 15px; }
        .hero p { font-size: 1.2rem; opacity: 0.9; }
        .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 25px; margin-top: 40px; }
        .card { background: rgba(255,255,255,0.95); border-radius: 20px; padding: 30px; box-shadow: 0 10px 40px rgba(0,0,0,0.15); transition: transform 0.3s; cursor: pointer; text-decoration: none; }
        .card:hover { transform: translateY(-10px); }
        .card-icon { width: 60px; height: 60px; border-radius: 15px; display: flex; align-items: center; justify-content: center; font-size: 1.8rem; margin-bottom: 20px; }
        .card-icon.blue { background: linear-gradient(135deg, #667eea, #764ba2); }
        .card-icon.green { background: linear-gradient(135deg, #11998e, #38ef7d); }
        .card-icon.orange { background: linear-gradient(135deg, #f093fb, #f5576c); }
        .card h3 { color: #333; font-size: 1.3rem; margin-bottom: 10px; }
        .card p { color: #666; line-height: 1.6; }
        .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin: 40px 0; }
        .stat-card { background: rgba(255,255,255,0.15); backdrop-filter: blur(10px); border-radius: 15px; padding: 25px; text-align: center; color: #fff; border: 1px solid rgba(255,255,255,0.2); }
        .stat-value { font-size: 2.5rem; font-weight: 700; }
        .stat-label { font-size: 0.9rem; opacity: 0.8; margin-top: 5px; }
        .dashboard-section { background: rgba(255,255,255,0.95); border-radius: 20px; padding: 30px; margin-top: 30px; }
        .section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; }
        .section-header h2 { color: #333; }
        .task-list { list-style: none; }
        .task-item { display: flex; align-items: center; padding: 15px; border-bottom: 1px solid #eee; gap: 15px; }
        .task-status { width: 12px; height: 12px; border-radius: 50%; }
        .task-status.done { background: #38ef7d; }
        .task-status.pending { background: #f7971e; }
        .task-status.urgent { background: #eb3349; }
        .task-title { flex: 1; color: #333; }
        .task-date { color: #999; font-size: 0.85rem; }
        .action-btn { padding: 12px 25px; border-radius: 25px; border: none; font-weight: 600; cursor: pointer; text-decoration: none; }
        .action-btn.primary { background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; }
        .action-btn.secondary { background: #f0f0f0; color: #333; }
        footer { text-align: center; padding: 30px; color: rgba(255,255,255,0.7); }
        @media (max-width: 768px) { .stats { grid-template-columns: repeat(2, 1fr); } .nav-links { display: none; } }
    </style>
</head>
<body>
    <nav>
        <a href="/" class="logo"><span>🏢</span><span>TechCorp</span></a>
        <div class="nav-links">
            <a href="/" class="{{ 'active' if active == 'home' else '' }}">Home</a>
            {% if user %}
            <a href="/dashboard" class="{{ 'active' if active == 'dashboard' else '' }}">Dashboard</a>
            <a href="/projects">Projects</a>
            <a href="/team">Team</a>
            {% endif %}
        </div>
        {% if user %}
        <div class="user-menu">
            <span>{{ user.name }}</span>
            <div class="avatar">{{ user.initials }}</div>
            <a href="/logout" class="auth-btn logout">Logout</a>
        </div>
        {% else %}
        <div class="auth-buttons">
            <a href="/signin" class="auth-btn signin">Sign In</a>
            <a href="/signup" class="auth-btn signup">Create Account</a>
        </div>
        {% endif %}
    </nav>
    {{ content | safe }}
    <footer>© 2024 TechCorp Inc. All rights reserved.</footer>
</body>
</html>
"""

HOME_CONTENT = """
<div class="hero"><h1>Welcome to TechCorp Portal</h1><p>Your central hub for company resources, collaboration tools, and employee services.</p></div>
<div class="container">
    <div class="stats">
        <div class="stat-card"><div class="stat-value">2,847</div><div class="stat-label">Active Employees</div></div>
        <div class="stat-card"><div class="stat-value">156</div><div class="stat-label">Active Projects</div></div>
        <div class="stat-card"><div class="stat-value">98.5%</div><div class="stat-label">System Uptime</div></div>
        <div class="stat-card"><div class="stat-value">24/7</div><div class="stat-label">Support Available</div></div>
    </div>
    <div class="cards">
        <a href="/dashboard" class="card"><div class="card-icon blue">📊</div><h3>Employee Dashboard</h3><p>View tasks, attendance, and metrics.</p></a>
        <div class="card"><div class="card-icon green">💼</div><h3>HR Services</h3><p>Leave requests and payroll info.</p></div>
        <div class="card"><div class="card-icon orange">📁</div><h3>Document Center</h3><p>Company policies and forms.</p></div>
    </div>
</div>
"""

DASHBOARD_CONTENT = """
<div class="container">
    <div class="stats">
        <div class="stat-card"><div class="stat-value">5</div><div class="stat-label">Tasks Due Today</div></div>
        <div class="stat-card"><div class="stat-value">12</div><div class="stat-label">Unread Messages</div></div>
        <div class="stat-card"><div class="stat-value">3</div><div class="stat-label">Meetings Today</div></div>
        <div class="stat-card"><div class="stat-value">87%</div><div class="stat-label">Tasks Completed</div></div>
    </div>
    <div class="dashboard-section">
        <div class="section-header"><h2>📋 Today's Tasks</h2><button class="action-btn secondary">View All</button></div>
        <ul class="task-list">
            <li class="task-item"><div class="task-status urgent"></div><span class="task-title">Complete Q4 financial report</span><span class="task-date">Due: Today, 5:00 PM</span></li>
            <li class="task-item"><div class="task-status pending"></div><span class="task-title">Review marketing proposal</span><span class="task-date">Due: Today, 3:00 PM</span></li>
            <li class="task-item"><div class="task-status done"></div><span class="task-title">Submit timesheet</span><span class="task-date">Completed</span></li>
        </ul>
    </div>
</div>
"""

# ============================================================
#               REAL PORTAL ROUTES (Legitimate)
# ============================================================

@app.route("/")
def home():
    user = get_current_user()
    return render_template_string(PORTAL_BASE, title="Welcome", active="home", content=HOME_CONTENT, user=user)

@app.route("/signin", methods=["GET", "POST"])
def signin():
    error = None
    success = request.args.get("success")
    if request.method == "POST":
        email = request.form.get("email", "").lower()
        password = request.form.get("password", "")
        if email in users and users[email]["password"] == password:
            session["user_email"] = email
            return redirect("/dashboard")
        error = "Invalid email or password."
    return render_template_string(AUTH_PAGE, title="Sign In", subtitle="Welcome back!", mode="signin", form_content=SIGNIN_FORM, error=error, success=success)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "").lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if email in users:
            error = "Account already exists."
        elif password != confirm:
            error = "Passwords don't match."
        else:
            users[email] = {"name": name, "password": password}
            return redirect("/signin?success=Account+created!+Please+sign+in.")
    return render_template_string(AUTH_PAGE, title="Create Account", subtitle="Join TechCorp today", mode="signup", form_content=SIGNUP_FORM, error=error, success=None)

@app.route("/logout")
def logout():
    session.pop("user_email", None)
    return redirect("/")

@app.route("/dashboard")
def dashboard():
    user = get_current_user()
    if not user:
        return redirect("/signin")
    return render_template_string(PORTAL_BASE, title="Dashboard", active="dashboard", content=DASHBOARD_CONTENT, user=user)

@app.route("/projects")
@app.route("/team")
@app.route("/settings")
def coming_soon():
    user = get_current_user()
    if not user:
        return redirect("/signin")
    return render_template_string(PORTAL_BASE, title="Coming Soon", active="", content="<div class='container'><div class='dashboard-section'><h2>🚀 Coming Soon</h2></div></div>", user=user)

# ============================================================
#               DECOY ROUTES (Hidden Honeypots)
# ============================================================

# Layer 1: Application Decoys
@app.route("/admin", methods=["GET", "POST"])
@app.route("/administrator", methods=["GET", "POST"])
def admin_decoy():
    ip = request.remote_addr
    if request.method == "POST":
        user = request.form.get("username", "")
        log_decoy(f"CREDENTIAL_CAPTURED | user={user}", "CRITICAL", request.path, ip)
    else:
        log_decoy("ADMIN_PAGE_VIEW", "MEDIUM", request.path, ip)
    return DECOY_LOGIN

@app.route("/wp-admin")
@app.route("/wp-login.php")
@app.route("/cpanel")
@app.route("/backup")
@app.route("/config")
def app_decoy():
    ip = request.remote_addr
    log_decoy("APP_DECOY_HIT", "MEDIUM", request.path, ip)
    return DECOY_LOGIN

# Layer 2: Database Decoys
@app.route("/phpmyadmin", methods=["GET", "POST"])
@app.route("/pma", methods=["GET", "POST"])
@app.route("/mysql", methods=["GET", "POST"])
def phpmyadmin_decoy():
    ip = request.remote_addr
    if request.method == "POST":
        user = request.form.get("pma_username", "")
        log_decoy(f"PHPMYADMIN_CREDENTIAL | user={user}", "CRITICAL", request.path, ip)
    else:
        log_decoy("PHPMYADMIN_VIEW", "CRITICAL", request.path, ip)
    return PHPMYADMIN_LOGIN

# Layer 3: API Decoys
@app.route("/api/admin", methods=["GET", "POST"])
@app.route("/api/token", methods=["GET", "POST"])
@app.route("/api/users", methods=["GET"])
def api_decoy():
    ip = request.remote_addr
    log_decoy("API_DECOY_HIT", "HIGH", request.path, ip)
    if "users" in request.path:
        return json.dumps({"users": [{"id": 1, "username": "admin", "email": "admin@company.com"}]}), 200
    if "token" in request.path:
        return json.dumps({"access_token": generate_fake_token(), "token_type": "Bearer"}), 200
    return json.dumps({"error": "authentication_required"}), 401

# Layer 4: File System Decoys
@app.route("/.env")
@app.route("/.env.local")
@app.route("/.env.production")
def env_decoy():
    ip = request.remote_addr
    log_decoy("ENV_FILE_ACCESS", "CRITICAL", request.path, ip)
    return f"""# Application Environment - CONFIDENTIAL
DB_HOST=db.internal.company.com
DB_USER=portal_admin
DB_PASSWORD={generate_fake_api_key()[:16]}
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY={generate_fake_api_key()}
STRIPE_SECRET=sk_live_{''.join(random.choices(string.ascii_letters + string.digits, k=24))}
# WARNING: This file is monitored
""", 200, {"Content-Type": "text/plain"}

@app.route("/wp-config.php")
@app.route("/config.php")
def config_decoy():
    ip = request.remote_addr
    log_decoy("CONFIG_PHP_ACCESS", "CRITICAL", request.path, ip)
    return f"<?php\ndefine('DB_PASSWORD', '{generate_fake_api_key()[:16]}');\n?>", 200

@app.route("/backup.sql")
@app.route("/database.sql")
def sql_decoy():
    ip = request.remote_addr
    log_decoy("SQL_BACKUP_ACCESS", "CRITICAL", request.path, ip)
    return "-- MySQL Dump\nINSERT INTO users VALUES (1,'admin','admin@company.com');", 200

@app.route("/.git/config")
@app.route("/.git/HEAD")
def git_decoy():
    ip = request.remote_addr
    log_decoy("GIT_REPO_PROBE", "HIGH", request.path, ip)
    return "ref: refs/heads/main\n", 200

# Layer 5: Vulnerability Decoys
@app.route("/shell")
@app.route("/cmd")
def shell_decoy():
    ip = request.remote_addr
    cmd = request.args.get("cmd", request.args.get("c", ""))
    log_decoy(f"SHELL_ATTEMPT | cmd={cmd}", "CRITICAL", request.path, ip)
    return json.dumps({"error": "command not found"}), 200

@app.route("/robots.txt")
def robots():
    return """User-agent: *
Disallow: /admin
Disallow: /backup
Disallow: /phpmyadmin
Disallow: /.env
""", 200, {"Content-Type": "text/plain"}

# ============================================================
#                    START SERVER
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("🏢 UNIFIED SERVER - TechCorp Portal + Hidden Honeypots")
    print("=" * 60)
    print("🌐 Single Access Point: http://localhost:8000")
    print("")
    print("📱 REAL ROUTES (Legitimate Portal):")
    print("   /           → Homepage")
    print("   /signin     → Sign In")
    print("   /signup     → Create Account")
    print("   /dashboard  → Employee Dashboard")
    print("")
    print("🍯 DECOY ROUTES (Hidden Honeypots):")
    print("   /admin, /phpmyadmin, /.env, /api/admin, etc.")
    print("")
    print("📊 Dashboard: http://localhost:7001")
    print("🧠 Detector:  python detector.py")
    print("=" * 60)
    app.run(host="0.0.0.0", port=8000, debug=True)
