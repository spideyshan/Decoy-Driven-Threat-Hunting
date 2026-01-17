from flask import Flask, render_template_string, request, redirect, session, flash
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Simple in-memory user storage (for demo purposes)
users = {
    "john@techcorp.com": {"name": "John Smith", "password": "demo123"},
    "jane@techcorp.com": {"name": "Jane Doe", "password": "demo123"}
}

# ============================================================
#                    AUTH PAGE TEMPLATE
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
        
        body {
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .auth-container {
            width: 100%;
            max-width: 450px;
            padding: 20px;
        }
        
        .auth-box {
            background: rgba(255,255,255,0.98);
            border-radius: 24px;
            padding: 50px 40px;
            box-shadow: 0 25px 50px rgba(0,0,0,0.25);
        }
        
        .logo {
            text-align: center;
            margin-bottom: 35px;
        }
        
        .logo-icon {
            font-size: 3rem;
            margin-bottom: 10px;
        }
        
        .logo h1 {
            color: #333;
            font-size: 1.8rem;
            font-weight: 700;
        }
        
        .logo p {
            color: #666;
            font-size: 0.95rem;
            margin-top: 8px;
        }
        
        .tabs {
            display: flex;
            margin-bottom: 30px;
            border-radius: 12px;
            background: #f5f5f5;
            padding: 5px;
        }
        
        .tab {
            flex: 1;
            padding: 12px;
            text-align: center;
            text-decoration: none;
            color: #666;
            font-weight: 600;
            border-radius: 8px;
            transition: all 0.3s;
        }
        
        .tab.active {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: #fff;
        }
        
        .tab:hover:not(.active) {
            color: #333;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            color: #333;
            font-weight: 600;
            margin-bottom: 8px;
            font-size: 0.9rem;
        }
        
        .form-group input {
            width: 100%;
            padding: 14px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            font-size: 1rem;
            transition: all 0.3s;
        }
        
        .form-group input:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 4px rgba(102,126,234,0.1);
        }
        
        .form-group input::placeholder {
            color: #aaa;
        }
        
        .checkbox-group {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 25px;
        }
        
        .checkbox-group label {
            display: flex;
            align-items: center;
            gap: 8px;
            color: #666;
            font-size: 0.9rem;
            cursor: pointer;
        }
        
        .checkbox-group input[type="checkbox"] {
            width: 18px;
            height: 18px;
            cursor: pointer;
        }
        
        .forgot-link {
            color: #667eea;
            text-decoration: none;
            font-size: 0.9rem;
            font-weight: 500;
        }
        
        .forgot-link:hover {
            text-decoration: underline;
        }
        
        .submit-btn {
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: #fff;
            border: none;
            border-radius: 12px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(102,126,234,0.4);
        }
        
        .divider {
            display: flex;
            align-items: center;
            margin: 25px 0;
            color: #999;
            font-size: 0.85rem;
        }
        
        .divider::before, .divider::after {
            content: '';
            flex: 1;
            height: 1px;
            background: #e0e0e0;
        }
        
        .divider span {
            padding: 0 15px;
        }
        
        .social-btns {
            display: flex;
            gap: 15px;
        }
        
        .social-btn {
            flex: 1;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            background: #fff;
            font-size: 1.3rem;
            cursor: pointer;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }
        
        .social-btn span {
            font-size: 0.9rem;
            color: #666;
        }
        
        .social-btn:hover {
            border-color: #667eea;
            background: #f8f9ff;
        }
        
        .terms {
            margin-top: 20px;
            text-align: center;
            font-size: 0.85rem;
            color: #888;
            line-height: 1.6;
        }
        
        .terms a {
            color: #667eea;
            text-decoration: none;
        }
        
        .flash-message {
            padding: 12px 16px;
            border-radius: 10px;
            margin-bottom: 20px;
            font-size: 0.9rem;
        }
        
        .flash-error {
            background: #ffe6e6;
            color: #cc0000;
            border: 1px solid #ffcccc;
        }
        
        .flash-success {
            background: #e6ffe6;
            color: #006600;
            border: 1px solid #ccffcc;
        }
        
        .back-link {
            position: absolute;
            top: 30px;
            left: 30px;
            color: #fff;
            text-decoration: none;
            display: flex;
            align-items: center;
            gap: 8px;
            font-weight: 500;
            opacity: 0.9;
        }
        
        .back-link:hover {
            opacity: 1;
        }
    </style>
</head>
<body>
    <a href="/" class="back-link">← Back to Home</a>
    
    <div class="auth-container">
        <div class="auth-box">
            <div class="logo">
                <div class="logo-icon">🏢</div>
                <h1>TechCorp</h1>
                <p>{{ subtitle }}</p>
            </div>
            
            <div class="tabs">
                <a href="/signin" class="tab {{ 'active' if mode == 'signin' else '' }}">Sign In</a>
                <a href="/signup" class="tab {{ 'active' if mode == 'signup' else '' }}">Create Account</a>
            </div>
            
            {% if error %}
            <div class="flash-message flash-error">{{ error }}</div>
            {% endif %}
            {% if success %}
            <div class="flash-message flash-success">{{ success }}</div>
            {% endif %}
            
            {{ form_content | safe }}
        </div>
    </div>
</body>
</html>
"""

SIGNIN_FORM = """
<form method="POST" action="/signin">
    <div class="form-group">
        <label for="email">Email Address</label>
        <input type="email" id="email" name="email" placeholder="you@company.com" required>
    </div>
    
    <div class="form-group">
        <label for="password">Password</label>
        <input type="password" id="password" name="password" placeholder="Enter your password" required>
    </div>
    
    <div class="checkbox-group">
        <label>
            <input type="checkbox" name="remember"> Remember me
        </label>
        <a href="#" class="forgot-link">Forgot password?</a>
    </div>
    
    <button type="submit" class="submit-btn">Sign In</button>
    
    <div class="divider"><span>or continue with</span></div>
    
    <div class="social-btns">
        <button type="button" class="social-btn">🔷 <span>Google</span></button>
        <button type="button" class="social-btn">🍎 <span>Apple</span></button>
        <button type="button" class="social-btn">🔗 <span>SSO</span></button>
    </div>
</form>
"""

SIGNUP_FORM = """
<form method="POST" action="/signup">
    <div class="form-group">
        <label for="name">Full Name</label>
        <input type="text" id="name" name="name" placeholder="John Smith" required>
    </div>
    
    <div class="form-group">
        <label for="email">Work Email</label>
        <input type="email" id="email" name="email" placeholder="you@company.com" required>
    </div>
    
    <div class="form-group">
        <label for="password">Password</label>
        <input type="password" id="password" name="password" placeholder="Create a strong password" required minlength="6">
    </div>
    
    <div class="form-group">
        <label for="confirm_password">Confirm Password</label>
        <input type="password" id="confirm_password" name="confirm_password" placeholder="Confirm your password" required>
    </div>
    
    <button type="submit" class="submit-btn">Create Account</button>
    
    <div class="divider"><span>or sign up with</span></div>
    
    <div class="social-btns">
        <button type="button" class="social-btn">🔷 <span>Google</span></button>
        <button type="button" class="social-btn">🍎 <span>Apple</span></button>
    </div>
    
    <p class="terms">
        By creating an account, you agree to our<br>
        <a href="#">Terms of Service</a> and <a href="#">Privacy Policy</a>
    </p>
</form>
"""

# ============================================================
#                    PORTAL BASE TEMPLATE
# ============================================================

PORTAL_BASE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - TechCorp Portal</title>
    <meta name="description" content="TechCorp Employee Portal - Access company resources and services">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        
        nav {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 15px 40px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }
        
        .logo {
            display: flex;
            align-items: center;
            gap: 10px;
            color: #fff;
            font-size: 1.5rem;
            font-weight: 700;
            text-decoration: none;
        }
        
        .nav-links {
            display: flex;
            gap: 30px;
        }
        
        .nav-links a {
            color: rgba(255,255,255,0.9);
            text-decoration: none;
            font-weight: 500;
            transition: color 0.3s;
        }
        
        .nav-links a:hover { color: #fff; }
        .nav-links a.active { color: #fff; border-bottom: 2px solid #fff; padding-bottom: 5px; }
        
        .user-menu {
            display: flex;
            align-items: center;
            gap: 15px;
            color: #fff;
        }
        
        .avatar {
            width: 40px;
            height: 40px;
            background: linear-gradient(135deg, #f093fb, #f5576c);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 600;
        }
        
        .auth-buttons {
            display: flex;
            gap: 12px;
        }
        
        .auth-btn {
            padding: 10px 22px;
            border-radius: 25px;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s;
        }
        
        .auth-btn.signin {
            color: #fff;
            border: 2px solid rgba(255,255,255,0.5);
        }
        
        .auth-btn.signin:hover {
            background: rgba(255,255,255,0.1);
            border-color: #fff;
        }
        
        .auth-btn.signup {
            background: #fff;
            color: #667eea;
        }
        
        .auth-btn.signup:hover {
            transform: scale(1.05);
        }
        
        .auth-btn.logout {
            color: #fff;
            border: 2px solid rgba(255,255,255,0.5);
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
        }
        
        .hero {
            text-align: center;
            color: #fff;
            padding: 60px 20px;
        }
        
        .hero h1 {
            font-size: 3rem;
            margin-bottom: 15px;
            text-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }
        
        .hero p {
            font-size: 1.2rem;
            opacity: 0.9;
            max-width: 600px;
            margin: 0 auto;
        }
        
        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 25px;
            margin-top: 40px;
        }
        
        .card {
            background: rgba(255,255,255,0.95);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.15);
            transition: all 0.3s ease;
            cursor: pointer;
            text-decoration: none;
        }
        
        .card:hover {
            transform: translateY(-10px);
            box-shadow: 0 20px 50px rgba(0,0,0,0.25);
        }
        
        .card-icon {
            width: 60px;
            height: 60px;
            border-radius: 15px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.8rem;
            margin-bottom: 20px;
        }
        
        .card-icon.blue { background: linear-gradient(135deg, #667eea, #764ba2); }
        .card-icon.green { background: linear-gradient(135deg, #11998e, #38ef7d); }
        .card-icon.orange { background: linear-gradient(135deg, #f093fb, #f5576c); }
        .card-icon.yellow { background: linear-gradient(135deg, #f7971e, #ffd200); }
        .card-icon.purple { background: linear-gradient(135deg, #8e2de2, #4a00e0); }
        .card-icon.red { background: linear-gradient(135deg, #eb3349, #f45c43); }
        
        .card h3 {
            color: #333;
            font-size: 1.3rem;
            margin-bottom: 10px;
        }
        
        .card p {
            color: #666;
            font-size: 0.95rem;
            line-height: 1.6;
        }
        
        .stats {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin: 40px 0;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.15);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            color: #fff;
            border: 1px solid rgba(255,255,255,0.2);
        }
        
        .stat-value {
            font-size: 2.5rem;
            font-weight: 700;
        }
        
        .stat-label {
            font-size: 0.9rem;
            opacity: 0.8;
            margin-top: 5px;
        }
        
        .dashboard-section {
            background: rgba(255,255,255,0.95);
            border-radius: 20px;
            padding: 30px;
            margin-top: 30px;
        }
        
        .section-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 25px;
        }
        
        .section-header h2 {
            color: #333;
            font-size: 1.4rem;
        }
        
        .task-list {
            list-style: none;
        }
        
        .task-item {
            display: flex;
            align-items: center;
            padding: 15px;
            border-bottom: 1px solid #eee;
            gap: 15px;
        }
        
        .task-item:last-child { border-bottom: none; }
        
        .task-status {
            width: 12px;
            height: 12px;
            border-radius: 50%;
        }
        
        .task-status.done { background: #38ef7d; }
        .task-status.pending { background: #f7971e; }
        .task-status.urgent { background: #eb3349; }
        
        .task-title {
            flex: 1;
            color: #333;
        }
        
        .task-date {
            color: #999;
            font-size: 0.85rem;
        }
        
        .quick-actions {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            margin-top: 20px;
        }
        
        .action-btn {
            padding: 12px 25px;
            border-radius: 25px;
            border: none;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            text-decoration: none;
        }
        
        .action-btn.primary {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: #fff;
        }
        
        .action-btn.secondary {
            background: #f0f0f0;
            color: #333;
        }
        
        .action-btn:hover {
            transform: scale(1.05);
        }
        
        footer {
            text-align: center;
            padding: 30px;
            color: rgba(255,255,255,0.7);
            font-size: 0.9rem;
        }
        
        .welcome-banner {
            background: rgba(255,255,255,0.15);
            border-radius: 15px;
            padding: 20px 30px;
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            color: #fff;
            border: 1px solid rgba(255,255,255,0.2);
        }
        
        @media (max-width: 768px) {
            .stats { grid-template-columns: repeat(2, 1fr); }
            .hero h1 { font-size: 2rem; }
            nav { padding: 15px 20px; }
            .nav-links { display: none; }
        }
    </style>
</head>
<body>
    <nav>
        <a href="/" class="logo">
            <span>🏢</span>
            <span>TechCorp</span>
        </a>
        <div class="nav-links">
            <a href="/" class="{{ 'active' if active == 'home' else '' }}">Home</a>
            {% if user %}
            <a href="/dashboard" class="{{ 'active' if active == 'dashboard' else '' }}">Dashboard</a>
            <a href="/projects">Projects</a>
            <a href="/team">Team</a>
            <a href="/settings">Settings</a>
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
    <footer>
        © 2024 TechCorp Inc. All rights reserved. | Privacy Policy | Terms of Service
    </footer>
</body>
</html>
"""

HOME_CONTENT = """
<div class="hero">
    <h1>Welcome to TechCorp Portal</h1>
    <p>Your central hub for company resources, collaboration tools, and employee services.</p>
</div>

<div class="container">
    <div class="stats">
        <div class="stat-card">
            <div class="stat-value">2,847</div>
            <div class="stat-label">Active Employees</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">156</div>
            <div class="stat-label">Active Projects</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">98.5%</div>
            <div class="stat-label">System Uptime</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">24/7</div>
            <div class="stat-label">Support Available</div>
        </div>
    </div>
    
    <div class="cards">
        <a href="/dashboard" class="card">
            <div class="card-icon blue">📊</div>
            <h3>Employee Dashboard</h3>
            <p>View your tasks, attendance records, and performance metrics in one place.</p>
        </a>
        <div class="card">
            <div class="card-icon green">💼</div>
            <h3>HR Services</h3>
            <p>Access leave requests, payroll information, and benefits management.</p>
        </div>
        <div class="card">
            <div class="card-icon orange">📁</div>
            <h3>Document Center</h3>
            <p>Browse company policies, forms, and shared resources.</p>
        </div>
        <div class="card">
            <div class="card-icon yellow">🎯</div>
            <h3>Project Hub</h3>
            <p>Collaborate on projects, track milestones, and manage deliverables.</p>
        </div>
        <div class="card">
            <div class="card-icon purple">💬</div>
            <h3>Team Chat</h3>
            <p>Connect with colleagues through our secure messaging platform.</p>
        </div>
        <div class="card">
            <div class="card-icon red">🎓</div>
            <h3>Learning Portal</h3>
            <p>Explore training courses and professional development resources.</p>
        </div>
    </div>
</div>
"""

DASHBOARD_CONTENT = """
<div class="container">
    <div class="welcome-banner">
        <div>
            <strong style="font-size: 1.2rem;">👋 Welcome back, {{ user.name }}!</strong>
            <p style="opacity: 0.8; margin-top: 5px;">Here's your overview for today</p>
        </div>
        <div style="font-size: 0.9rem; opacity: 0.8;">
            Last login: Jan 17, 2026 at 9:30 AM
        </div>
    </div>
    
    <div class="stats">
        <div class="stat-card">
            <div class="stat-value">5</div>
            <div class="stat-label">Tasks Due Today</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">12</div>
            <div class="stat-label">Unread Messages</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">3</div>
            <div class="stat-label">Meetings Today</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">87%</div>
            <div class="stat-label">Tasks Completed</div>
        </div>
    </div>
    
    <div class="dashboard-section">
        <div class="section-header">
            <h2>📋 Today's Tasks</h2>
            <button class="action-btn secondary">View All</button>
        </div>
        <ul class="task-list">
            <li class="task-item">
                <div class="task-status urgent"></div>
                <span class="task-title">Complete Q4 financial report</span>
                <span class="task-date">Due: Today, 5:00 PM</span>
            </li>
            <li class="task-item">
                <div class="task-status pending"></div>
                <span class="task-title">Review marketing proposal draft</span>
                <span class="task-date">Due: Today, 3:00 PM</span>
            </li>
            <li class="task-item">
                <div class="task-status done"></div>
                <span class="task-title">Submit timesheet for approval</span>
                <span class="task-date">Completed</span>
            </li>
            <li class="task-item">
                <div class="task-status pending"></div>
                <span class="task-title">Prepare for client meeting</span>
                <span class="task-date">Due: Tomorrow</span>
            </li>
            <li class="task-item">
                <div class="task-status done"></div>
                <span class="task-title">Update project documentation</span>
                <span class="task-date">Completed</span>
            </li>
        </ul>
        <div class="quick-actions">
            <button class="action-btn primary">+ Add New Task</button>
            <button class="action-btn secondary">📅 View Calendar</button>
            <button class="action-btn secondary">📧 Check Messages</button>
        </div>
    </div>
</div>
"""

# ============================================================
#                    AUTH ROUTES
# ============================================================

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
        else:
            error = "Invalid email or password. Please try again."
    
    return render_template_string(AUTH_PAGE,
                                  title="Sign In",
                                  subtitle="Welcome back! Sign in to continue.",
                                  mode="signin",
                                  form_content=SIGNIN_FORM,
                                  error=error,
                                  success=success)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "").lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        
        if email in users:
            error = "An account with this email already exists."
        elif password != confirm_password:
            error = "Passwords do not match."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        else:
            # Create new user
            users[email] = {"name": name, "password": password}
            return redirect("/signin?success=Account+created+successfully!+Please+sign+in.")
    
    return render_template_string(AUTH_PAGE,
                                  title="Create Account",
                                  subtitle="Join TechCorp today",
                                  mode="signup",
                                  form_content=SIGNUP_FORM,
                                  error=error,
                                  success=None)

@app.route("/logout")
def logout():
    session.pop("user_email", None)
    return redirect("/")

# ============================================================
#                    HELPER FUNCTION
# ============================================================

def get_current_user():
    if "user_email" in session:
        email = session["user_email"]
        if email in users:
            user = users[email]
            initials = "".join([n[0].upper() for n in user["name"].split()[:2]])
            return {"name": user["name"], "email": email, "initials": initials}
    return None

# ============================================================
#                    MAIN ROUTES
# ============================================================

@app.route("/")
def home():
    user = get_current_user()
    return render_template_string(PORTAL_BASE, 
                                  title="Welcome",
                                  active="home",
                                  content=HOME_CONTENT,
                                  user=user)

@app.route("/dashboard")
def dashboard():
    user = get_current_user()
    if not user:
        return redirect("/signin")
    
    content = render_template_string(DASHBOARD_CONTENT, user=user)
    return render_template_string(PORTAL_BASE,
                                  title="Dashboard", 
                                  active="dashboard",
                                  content=content,
                                  user=user)

@app.route("/projects")
def projects():
    user = get_current_user()
    if not user:
        return redirect("/signin")
    return render_template_string(PORTAL_BASE,
                                  title="Projects",
                                  active="projects", 
                                  content="<div class='container'><div class='dashboard-section'><h2>🚀 Coming Soon</h2><p style='color:#666;margin-top:15px;'>Project management module is under development.</p></div></div>",
                                  user=user)

@app.route("/team")
def team():
    user = get_current_user()
    if not user:
        return redirect("/signin")
    return render_template_string(PORTAL_BASE,
                                  title="Team",
                                  active="team",
                                  content="<div class='container'><div class='dashboard-section'><h2>👥 Coming Soon</h2><p style='color:#666;margin-top:15px;'>Team directory is being built.</p></div></div>",
                                  user=user)

@app.route("/settings")
def settings():
    user = get_current_user()
    if not user:
        return redirect("/signin")
    return render_template_string(PORTAL_BASE,
                                  title="Settings",
                                  active="settings",
                                  content="<div class='container'><div class='dashboard-section'><h2>⚙️ Settings</h2><p style='color:#666;margin-top:15px;'>Account settings coming soon.</p></div></div>",
                                  user=user)

if __name__ == "__main__":
    print("🏢 TechCorp Portal running on port 5001")
    print("   Visit http://localhost:5001")
    print("   Demo accounts: john@techcorp.com / demo123")
    app.run(host="0.0.0.0", port=5001, debug=True)
