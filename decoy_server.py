from flask import Flask, request, render_template_string
from datetime import datetime
import json
import random
import string

app = Flask(__name__)

LOG = "logs.txt"

def log(event, level, endpoint, ip):
    """Log decoy hit with timestamp, severity, endpoint, and IP"""
    with open(LOG, "a") as f:
        f.write(f"{datetime.now()} | {level} | {endpoint} | {ip} | {event}\n")

def generate_fake_token():
    """Generate realistic-looking fake JWT token"""
    header = ''.join(random.choices(string.ascii_letters + string.digits, k=36))
    payload = ''.join(random.choices(string.ascii_letters + string.digits, k=86))
    signature = ''.join(random.choices(string.ascii_letters + string.digits, k=43))
    return f"eyJ{header}.eyJ{payload}.{signature}"

def generate_fake_api_key():
    """Generate realistic-looking fake API key"""
    prefix = random.choice(["sk_live_", "pk_live_", "api_", "key_"])
    return prefix + ''.join(random.choices(string.ascii_letters + string.digits, k=32))

# ============================================================
#                    REALISTIC HTML TEMPLATES
# ============================================================

LOGIN_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Login - Corporate Portal</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
               min-height: 100vh; display: flex; align-items: center; justify-content: center; }
        .login-box { background: #fff; padding: 40px; border-radius: 10px; box-shadow: 0 15px 35px rgba(0,0,0,0.3);
                     width: 380px; }
        .logo { text-align: center; margin-bottom: 30px; }
        .logo h1 { color: #1a1a2e; font-size: 24px; }
        .logo span { color: #666; font-size: 12px; }
        input { width: 100%; padding: 12px 15px; margin-bottom: 15px; border: 1px solid #ddd;
                border-radius: 5px; font-size: 14px; }
        input:focus { outline: none; border-color: #667eea; }
        button { width: 100%; padding: 12px; background: linear-gradient(135deg, #667eea, #764ba2);
                 color: #fff; border: none; border-radius: 5px; font-size: 16px; cursor: pointer; }
        button:hover { opacity: 0.9; }
        .footer { text-align: center; margin-top: 20px; color: #999; font-size: 12px; }
        .remember { display: flex; align-items: center; margin-bottom: 20px; font-size: 14px; color: #666; }
        .remember input { width: auto; margin-right: 8px; }
    </style>
</head>
<body>
    <div class="login-box">
        <div class="logo">
            <h1>🏢 Corporate Portal</h1>
            <span>Administrator Access</span>
        </div>
        <form method="POST" action="{{ endpoint }}">
            <input type="text" name="username" placeholder="Username or Email" required>
            <input type="password" name="password" placeholder="Password" required>
            <div class="remember">
                <input type="checkbox" name="remember"> Remember me
            </div>
            <button type="submit">Sign In</button>
        </form>
        <div class="footer">
            <a href="#" style="color: #667eea; text-decoration: none;">Forgot password?</a>
            <p style="margin-top: 10px;">© 2024 Corporate Systems Inc.</p>
        </div>
    </div>
</body>
</html>
"""

PHPMYADMIN_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>phpMyAdmin</title>
    <style>
        body { font-family: sans-serif; background: #f3f3f3; margin: 0; padding: 20px; }
        .container { max-width: 500px; margin: 50px auto; background: #fff; border: 1px solid #ccc; }
        .header { background: #f5f5f5; padding: 10px 15px; border-bottom: 1px solid #ccc; }
        .header img { height: 30px; }
        .header h1 { font-size: 18px; color: #333; display: inline; margin-left: 10px; }
        .content { padding: 20px; }
        .form-group { margin-bottom: 15px; }
        .form-group label { display: block; margin-bottom: 5px; color: #333; font-size: 14px; }
        .form-group input, .form-group select { width: 100%; padding: 8px; border: 1px solid #ccc; font-size: 14px; }
        .btn { background: #f5f5f5; border: 1px solid #ccc; padding: 8px 20px; cursor: pointer; }
        .btn:hover { background: #e8e8e8; }
        .server-info { background: #ffffcc; padding: 10px; margin-bottom: 15px; font-size: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <span style="font-size: 24px;">🐬</span>
            <h1>phpMyAdmin</h1>
        </div>
        <div class="content">
            <div class="server-info">
                Server: <strong>localhost</strong> | MySQL: <strong>8.0.32</strong>
            </div>
            <form method="POST" action="/phpmyadmin">
                <div class="form-group">
                    <label>Username:</label>
                    <input type="text" name="pma_username" value="">
                </div>
                <div class="form-group">
                    <label>Password:</label>
                    <input type="password" name="pma_password">
                </div>
                <div class="form-group">
                    <label>Server Choice:</label>
                    <select name="server">
                        <option value="1">MySQL (localhost)</option>
                    </select>
                </div>
                <button type="submit" class="btn">Go</button>
            </form>
        </div>
    </div>
</body>
</html>
"""

WORDPRESS_ADMIN = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Log In ‹ Company Blog — WordPress</title>
    <style>
        body { background: #f1f1f1; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
               min-height: 100vh; display: flex; flex-direction: column; align-items: center; padding-top: 8%; }
        .login { width: 320px; }
        .login h1 { text-align: center; margin-bottom: 25px; }
        .login h1 a { background: url('data:image/svg+xml,...') no-repeat center;
                      width: 84px; height: 84px; display: inline-block; text-indent: -9999px; }
        .login-form { background: #fff; padding: 26px 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.13); }
        .login-form label { font-size: 14px; color: #72777c; display: block; margin-bottom: 3px; }
        .login-form input[type="text"], .login-form input[type="password"] {
            width: 100%; padding: 8px; font-size: 24px; margin-bottom: 16px; border: 1px solid #8c8f94; }
        .login-form .button-primary { background: #2271b1; border: 1px solid #2271b1; color: #fff;
                                       padding: 6px 18px; font-size: 13px; cursor: pointer; width: 100%; }
        .wp-logo { font-size: 40px; text-align: center; margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="login">
        <div class="wp-logo">📝</div>
        <form method="POST" action="/wp-admin" class="login-form">
            <label for="user_login">Username or Email Address</label>
            <input type="text" name="log" id="user_login">
            <label for="user_pass">Password</label>
            <input type="password" name="pwd" id="user_pass">
            <p style="margin-bottom: 16px;">
                <input type="checkbox" name="rememberme" id="rememberme">
                <label for="rememberme" style="display: inline;">Remember Me</label>
            </p>
            <input type="submit" class="button-primary" value="Log In">
        </form>
        <p style="text-align: center; margin-top: 20px;">
            <a href="#" style="color: #50575e;">Lost your password?</a>
        </p>
    </div>
</body>
</html>
"""

# ============================================================
#                    LAYER 1: APPLICATION DECOYS
# ============================================================

@app.route("/admin")
@app.route("/administrator")
@app.route("/admin-panel")
def admin_login_page():
    ip = request.remote_addr
    log("ADMIN_PAGE_VIEW", "MEDIUM", request.path, ip)
    return render_template_string(LOGIN_PAGE, endpoint=request.path)

@app.route("/admin", methods=["POST"])
@app.route("/administrator", methods=["POST"])
def admin_login_submit():
    ip = request.remote_addr
    user = request.form.get("username", "")
    pwd = request.form.get("password", "")
    log(f"CREDENTIAL_CAPTURED | user={user} | pwd_len={len(pwd)}", "CRITICAL", request.path, ip)
    return render_template_string("""
        <script>alert('Invalid credentials. This incident has been logged.');</script>
        <meta http-equiv="refresh" content="0;url={{ endpoint }}">
    """, endpoint=request.path)

@app.route("/wp-admin")
@app.route("/wp-login.php")
def wp_admin_page():
    ip = request.remote_addr
    log("WORDPRESS_ADMIN_VIEW", "MEDIUM", request.path, ip)
    return WORDPRESS_ADMIN

@app.route("/wp-admin", methods=["POST"])
def wp_admin_submit():
    ip = request.remote_addr
    user = request.form.get("log", "")
    pwd = request.form.get("pwd", "")
    log(f"WP_CREDENTIAL_CAPTURED | user={user} | pwd_len={len(pwd)}", "CRITICAL", request.path, ip)
    return "<h3>Error: Invalid username or password. <a href='/wp-admin'>Try again</a></h3>"

@app.route("/backup")
@app.route("/config")
@app.route("/internal-dashboard")
@app.route("/cpanel")
@app.route("/webmail")
def restricted_page():
    ip = request.remote_addr
    log("RESTRICTED_ACCESS_ATTEMPT", "MEDIUM", request.path, ip)
    return render_template_string(LOGIN_PAGE, endpoint=request.path)

# ============================================================
#                    LAYER 2: API DECOYS
# ============================================================

@app.route("/api/admin", methods=["GET", "POST"])
@app.route("/api/v1/admin", methods=["GET", "POST"])
@app.route("/api/v2/admin", methods=["GET", "POST"])
def api_admin():
    ip = request.remote_addr
    payload = request.get_data(as_text=True)
    log(f"API_ADMIN_PROBE | Payload: {payload[:200]}", "HIGH", request.path, ip)
    return json.dumps({
        "error": "authentication_required",
        "message": "Valid API key required",
        "code": 401,
        "documentation_url": "https://api.company.com/docs/auth"
    }), 401, {"Content-Type": "application/json"}

@app.route("/api/token", methods=["GET", "POST"])
def api_token():
    ip = request.remote_addr
    payload = request.get_data(as_text=True)
    log(f"API_TOKEN_REQUEST | Payload: {payload[:200]}", "HIGH", request.path, ip)
    # Return a fake but realistic-looking token
    return json.dumps({
        "access_token": generate_fake_token(),
        "token_type": "Bearer",
        "expires_in": 3600,
        "scope": "read write",
        "warning": "Token generated for monitoring purposes"
    }), 200, {"Content-Type": "application/json"}

@app.route("/api/users", methods=["GET"])
def api_users():
    ip = request.remote_addr
    log("API_USERS_ENUMERATION", "HIGH", "/api/users", ip)
    # Return fake user data
    return json.dumps({
        "users": [
            {"id": 1, "username": "admin", "email": "admin@company.com", "role": "administrator"},
            {"id": 2, "username": "jsmith", "email": "j.smith@company.com", "role": "user"},
            {"id": 3, "username": "mwilson", "email": "m.wilson@company.com", "role": "user"},
        ],
        "total": 3,
        "page": 1
    }), 200, {"Content-Type": "application/json"}

@app.route("/api/export", methods=["GET", "POST"])
@app.route("/api/internal", methods=["GET", "POST"])
def api_internal():
    ip = request.remote_addr
    log("API_INTERNAL_ACCESS", "HIGH", request.path, ip)
    return json.dumps({
        "status": "error",
        "code": "RATE_LIMIT_EXCEEDED",
        "message": "Too many requests. Please wait 60 seconds.",
        "retry_after": 60
    }), 429, {"Content-Type": "application/json"}

@app.route("/graphql", methods=["GET", "POST"])
def graphql_endpoint():
    ip = request.remote_addr
    payload = request.get_data(as_text=True)
    log(f"GRAPHQL_PROBE | Query: {payload[:200]}", "HIGH", "/graphql", ip)
    return json.dumps({
        "errors": [{"message": "Must provide query string.", "locations": []}],
        "data": None
    }), 400, {"Content-Type": "application/json"}

# ============================================================
#                    LAYER 3: CREDENTIAL DECOYS
# ============================================================

@app.route("/login")
@app.route("/signin")
@app.route("/auth")
def login_page():
    ip = request.remote_addr
    log("LOGIN_PAGE_VIEW", "MEDIUM", request.path, ip)
    return render_template_string(LOGIN_PAGE, endpoint=request.path)

@app.route("/login", methods=["POST"])
@app.route("/signin", methods=["POST"])
@app.route("/auth", methods=["POST"])
def login_submit():
    ip = request.remote_addr
    user = request.form.get("username") or request.form.get("user") or request.form.get("email", "")
    pwd = request.form.get("password") or request.form.get("pass", "")
    log(f"CREDENTIAL_CAPTURED | user={user} | pwd_len={len(pwd)}", "CRITICAL", request.path, ip)
    return "<script>alert('Invalid username or password');window.location='"+request.path+"';</script>"

@app.route("/api-key")
@app.route("/secret-key")
@app.route("/fake-key")
def fake_api_key():
    ip = request.remote_addr
    log("API_KEY_ACCESS", "CRITICAL", request.path, ip)
    return json.dumps({
        "api_key": generate_fake_api_key(),
        "created_at": "2024-01-15T10:30:00Z",
        "expires_at": "2025-01-15T10:30:00Z",
        "permissions": ["read", "write", "admin"],
        "note": "This key is monitored for security purposes"
    }), 200, {"Content-Type": "application/json"}

# ============================================================
#                    LAYER 4: DATABASE DECOYS
# ============================================================

@app.route("/phpmyadmin")
@app.route("/phpmyadmin/")
@app.route("/pma")
@app.route("/mysql")
@app.route("/adminer")
def phpmyadmin_page():
    ip = request.remote_addr
    log("PHPMYADMIN_VIEW", "CRITICAL", request.path, ip)
    return PHPMYADMIN_PAGE

@app.route("/phpmyadmin", methods=["POST"])
def phpmyadmin_login():
    ip = request.remote_addr
    user = request.form.get("pma_username", "")
    pwd = request.form.get("pma_password", "")
    log(f"PHPMYADMIN_CREDENTIAL | user={user} | pwd_len={len(pwd)}", "CRITICAL", "/phpmyadmin", ip)
    return """
    <html><body style="font-family: sans-serif; padding: 20px;">
    <h3 style="color: #cc0000;">🚫 Access Denied</h3>
    <p>Cannot log in to the MySQL server. Error #1045 - Access denied for user.</p>
    <a href="/phpmyadmin">← Try again</a>
    </body></html>
    """

@app.route("/db/users", methods=["GET", "POST"])
@app.route("/db/export", methods=["GET", "POST"])
@app.route("/db/backup", methods=["GET", "POST"])
@app.route("/database/export", methods=["GET", "POST"])
def db_export():
    ip = request.remote_addr
    log("DATABASE_EXPORT_ATTEMPT", "CRITICAL", request.path, ip)
    return json.dumps({
        "error": "DatabaseError",
        "message": "Connection timeout. Server busy.",
        "code": 504,
        "retry_in": 30
    }), 504, {"Content-Type": "application/json"}

# ============================================================
#                    LAYER 5: FILE SYSTEM DECOYS
# ============================================================

@app.route("/.env")
@app.route("/.env.local")
@app.route("/.env.production")
def env_file():
    ip = request.remote_addr
    log("ENV_FILE_ACCESS", "CRITICAL", request.path, ip)
    # Return realistic-looking but fake credentials
    return f"""# Application Environment - CONFIDENTIAL
APP_NAME=CorporatePortal
APP_ENV=production
APP_DEBUG=false
APP_URL=https://portal.company.com

DB_CONNECTION=mysql
DB_HOST=db.internal.company.com
DB_PORT=3306
DB_DATABASE=portal_prod
DB_USERNAME=portal_admin
DB_PASSWORD=Pr0d_{generate_fake_api_key()[:12]}

REDIS_HOST=redis.internal.company.com
REDIS_PASSWORD={generate_fake_api_key()[:16]}

AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY={generate_fake_api_key()}
AWS_BUCKET=company-prod-assets

STRIPE_KEY={generate_fake_api_key()}
STRIPE_SECRET=sk_live_{''.join(random.choices(string.ascii_letters + string.digits, k=24))}

JWT_SECRET={generate_fake_token()[:32]}

# WARNING: This file is being monitored
""", 200, {"Content-Type": "text/plain"}

@app.route("/wp-config.php")
@app.route("/config.php")
@app.route("/settings.php")
def config_php():
    ip = request.remote_addr
    log("CONFIG_PHP_ACCESS", "CRITICAL", request.path, ip)
    return f"""<?php
/**
 * WordPress Database Configuration
 * @package WordPress
 */

define('DB_NAME', 'wp_production');
define('DB_USER', 'wp_admin');
define('DB_PASSWORD', '{generate_fake_api_key()[:16]}');
define('DB_HOST', 'mysql.company.internal');
define('DB_CHARSET', 'utf8mb4');

define('AUTH_KEY',         '{generate_fake_token()[:32]}');
define('SECURE_AUTH_KEY',  '{generate_fake_token()[:32]}');
define('LOGGED_IN_KEY',    '{generate_fake_token()[:32]}');

$table_prefix = 'wp_';
define('WP_DEBUG', false);

/* Security Notice: Access logged for review */
""", 200, {"Content-Type": "text/plain"}

@app.route("/backup.sql")
@app.route("/database.sql")
@app.route("/dump.sql")
@app.route("/files/backup.zip")
def backup_files():
    ip = request.remote_addr
    log("BACKUP_FILE_ACCESS", "CRITICAL", request.path, ip)
    return """-- MySQL Dump 8.0.32
-- Database: production_db
-- Generation Time: Jan 15, 2024

/*!40101 SET NAMES utf8mb4 */;

-- Table structure for `users`
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Dumping data (truncated for security)
INSERT INTO `users` VALUES (1,'admin','admin@company.com','$2y$10$...');
INSERT INTO `users` VALUES (2,'jsmith','jsmith@company.com','$2y$10$...');

-- WARNING: This dump is monitored for security
""", 200, {"Content-Type": "text/plain"}

@app.route("/.git/config")
@app.route("/.git/HEAD")
def git_files():
    ip = request.remote_addr
    log("GIT_REPO_PROBE", "HIGH", request.path, ip)
    if "HEAD" in request.path:
        return "ref: refs/heads/main\n", 200
    return """[core]
    repositoryformatversion = 0
    filemode = true
    bare = false
[remote "origin"]
    url = git@github.com:company/internal-portal.git
    fetch = +refs/heads/*:refs/remotes/origin/*
[branch "main"]
    remote = origin
    merge = refs/heads/main
""", 200, {"Content-Type": "text/plain"}

@app.route("/robots.txt")
def robots():
    ip = request.remote_addr
    log("ROBOTS_TXT_VIEW", "LOW", "/robots.txt", ip)
    return """User-agent: *
Disallow: /admin
Disallow: /backup
Disallow: /internal-dashboard
Disallow: /api/admin
Disallow: /db/export
Disallow: /.env
Disallow: /phpmyadmin
Disallow: /wp-admin
""", 200, {"Content-Type": "text/plain"}

# ============================================================
#                    LAYER 6: VULNERABILITY DECOYS
# ============================================================

@app.route("/cgi-bin/<path:subpath>")
def cgi_bin(subpath):
    ip = request.remote_addr
    log(f"CGI_BIN_EXPLOIT | Path: {subpath}", "HIGH", f"/cgi-bin/{subpath}", ip)
    return "Internal Server Error", 500

@app.route("/shell")
@app.route("/cmd")
@app.route("/exec")
def shell_access():
    ip = request.remote_addr
    cmd = request.args.get("cmd") or request.args.get("c") or request.args.get("command", "")
    log(f"SHELL_COMMAND_ATTEMPT | cmd={cmd}", "CRITICAL", request.path, ip)
    return json.dumps({
        "error": "CommandNotFound",
        "message": f"bash: {cmd}: command not found",
        "exit_code": 127
    }), 200, {"Content-Type": "application/json"}

@app.route("/xmlrpc.php", methods=["GET", "POST"])
def xmlrpc():
    ip = request.remote_addr
    payload = request.get_data(as_text=True)
    log(f"XMLRPC_EXPLOIT | Payload: {payload[:200]}", "HIGH", "/xmlrpc.php", ip)
    return """<?xml version="1.0" encoding="UTF-8"?>
<methodResponse>
  <fault>
    <value><string>XML-RPC server accepts POST requests only.</string></value>
  </fault>
</methodResponse>""", 200, {"Content-Type": "application/xml"}

@app.route("/actuator/health")
@app.route("/actuator/env")
@app.route("/actuator/info")
def spring_actuator():
    ip = request.remote_addr
    log("SPRING_ACTUATOR_PROBE", "HIGH", request.path, ip)
    if "health" in request.path:
        return json.dumps({"status": "UP", "components": {"db": {"status": "UP"}, "redis": {"status": "UP"}}}), 200
    return json.dumps({"status": "error", "message": "Actuator endpoint disabled"}), 403

# ============================================================
#                    START SERVER
# ============================================================

if __name__ == "__main__":
    print("🍯 Decoy Server (Realistic Honeypot) running on port 6001")
    print("📊 6 Layers: Application, API, Credential, Database, FileSystem, Vulnerability")
    print("🎭 Realistic decoys active - attackers will be fooled!")
    app.run(host="0.0.0.0", port=6001, debug=True)
