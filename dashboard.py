from flask import Flask, render_template_string, jsonify
import os

app = Flask(__name__)

# File paths
LOG_FILE = "logs.txt"
BLOCKED_FILE = "blocked.txt"
PROFILE_FILE = "profile.txt"
ALERTS_FILE = "alerts.txt"

def read_file_safe(filepath):
    """Safely read a file, return empty list if not exists"""
    if not os.path.exists(filepath):
        return []
    with open(filepath) as f:
        return [line.strip() for line in f.readlines() if line.strip()]

def parse_logs():
    """Parse logs into structured data"""
    logs = read_file_safe(LOG_FILE)
    parsed = []
    for log in logs:
        try:
            parts = log.split("|")
            parsed.append({
                "timestamp": parts[0].strip(),
                "severity": parts[1].strip(),
                "endpoint": parts[2].strip(),
                "ip": parts[3].strip(),
                "event": parts[4].strip() if len(parts) > 4 else ""
            })
        except:
            continue
    return parsed

def get_stats():
    """Calculate dashboard statistics"""
    logs = parse_logs()
    blocked = read_file_safe(BLOCKED_FILE)
    profiles = read_file_safe(PROFILE_FILE)
    alerts = read_file_safe(ALERTS_FILE)
    
    severity_counts = {"MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
    endpoint_counts = {}
    ip_counts = {}
    
    for log in logs:
        sev = log.get("severity", "MEDIUM")
        if sev in severity_counts:
            severity_counts[sev] += 1
        
        endpoint = log.get("endpoint", "")
        endpoint_counts[endpoint] = endpoint_counts.get(endpoint, 0) + 1
        
        ip = log.get("ip", "")
        ip_counts[ip] = ip_counts.get(ip, 0) + 1
    
    return {
        "total_events": len(logs),
        "blocked_count": len(blocked),
        "profile_count": len(profiles),
        "alert_count": len(alerts),
        "severity_counts": severity_counts,
        "top_endpoints": sorted(endpoint_counts.items(), key=lambda x: -x[1])[:5],
        "top_attackers": sorted(ip_counts.items(), key=lambda x: -x[1])[:5]
    }

# Dashboard HTML Template
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Threat Intelligence Dashboard</title>
    <meta name="description" content="Real-time threat monitoring and attack visualization dashboard">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
            min-height: 100vh;
            color: #e0e0e0;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        header {
            text-align: center;
            padding: 30px 0;
            margin-bottom: 30px;
            background: linear-gradient(90deg, rgba(255,0,128,0.1), rgba(0,212,255,0.1));
            border-radius: 20px;
            border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
        }
        
        h1 {
            font-size: 2.5rem;
            background: linear-gradient(90deg, #ff0080, #00d4ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        
        .subtitle {
            color: #888;
            font-size: 1rem;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.05);
            border-radius: 16px;
            padding: 25px;
            border: 1px solid rgba(255,255,255,0.1);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        
        .stat-card:hover {
            transform: translateY(-5px);
            border-color: rgba(255,255,255,0.2);
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        }
        
        .stat-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, var(--accent-color, #ff0080), transparent);
        }
        
        .stat-card.events { --accent-color: #00d4ff; }
        .stat-card.blocked { --accent-color: #ff4444; }
        .stat-card.profiles { --accent-color: #ffaa00; }
        .stat-card.alerts { --accent-color: #ff0080; }
        
        .stat-value {
            font-size: 3rem;
            font-weight: 700;
            color: #fff;
            margin-bottom: 5px;
        }
        
        .stat-label {
            color: #888;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .panels {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .panel {
            background: rgba(255,255,255,0.03);
            border-radius: 16px;
            border: 1px solid rgba(255,255,255,0.1);
            overflow: hidden;
        }
        
        .panel-header {
            padding: 20px;
            background: rgba(255,255,255,0.05);
            border-bottom: 1px solid rgba(255,255,255,0.1);
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .panel-header h2 {
            font-size: 1.1rem;
            font-weight: 600;
        }
        
        .panel-icon {
            width: 30px;
            height: 30px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1rem;
        }
        
        .panel-icon.red { background: rgba(255,68,68,0.2); }
        .panel-icon.blue { background: rgba(0,212,255,0.2); }
        .panel-icon.yellow { background: rgba(255,170,0,0.2); }
        .panel-icon.pink { background: rgba(255,0,128,0.2); }
        
        .panel-content {
            padding: 20px;
            max-height: 400px;
            overflow-y: auto;
        }
        
        .log-entry {
            padding: 12px 15px;
            margin-bottom: 10px;
            background: rgba(255,255,255,0.02);
            border-radius: 10px;
            border-left: 3px solid;
            font-size: 0.85rem;
            transition: all 0.2s ease;
        }
        
        .log-entry:hover {
            background: rgba(255,255,255,0.05);
        }
        
        .log-entry.MEDIUM { border-color: #ffaa00; }
        .log-entry.HIGH { border-color: #ff6b00; }
        .log-entry.CRITICAL { border-color: #ff0044; }
        
        .log-header {
            display: flex;
            justify-content: space-between;
            margin-bottom: 5px;
        }
        
        .log-endpoint {
            color: #00d4ff;
            font-weight: 600;
        }
        
        .log-time {
            color: #666;
            font-size: 0.75rem;
        }
        
        .log-details {
            display: flex;
            gap: 15px;
            color: #888;
            font-size: 0.8rem;
        }
        
        .severity-badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.7rem;
            font-weight: 600;
        }
        
        .severity-badge.MEDIUM { background: rgba(255,170,0,0.2); color: #ffaa00; }
        .severity-badge.HIGH { background: rgba(255,107,0,0.2); color: #ff6b00; }
        .severity-badge.CRITICAL { background: rgba(255,0,68,0.2); color: #ff0044; }
        
        .blocked-ip {
            padding: 10px 15px;
            margin-bottom: 8px;
            background: rgba(255,68,68,0.1);
            border-radius: 8px;
            border: 1px solid rgba(255,68,68,0.2);
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .blocked-icon {
            color: #ff4444;
        }
        
        .bar-chart {
            margin-top: 10px;
        }
        
        .bar-item {
            display: flex;
            align-items: center;
            margin-bottom: 12px;
            gap: 10px;
        }
        
        .bar-label {
            width: 120px;
            font-size: 0.85rem;
            color: #aaa;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        
        .bar-wrapper {
            flex: 1;
            height: 24px;
            background: rgba(255,255,255,0.05);
            border-radius: 12px;
            overflow: hidden;
        }
        
        .bar {
            height: 100%;
            background: linear-gradient(90deg, #ff0080, #00d4ff);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: flex-end;
            padding-right: 10px;
            font-size: 0.75rem;
            font-weight: 600;
            color: #fff;
            min-width: 30px;
        }
        
        .refresh-btn {
            position: fixed;
            bottom: 30px;
            right: 30px;
            width: 60px;
            height: 60px;
            border-radius: 50%;
            background: linear-gradient(135deg, #ff0080, #00d4ff);
            border: none;
            color: #fff;
            font-size: 1.5rem;
            cursor: pointer;
            box-shadow: 0 5px 30px rgba(255,0,128,0.4);
            transition: all 0.3s ease;
        }
        
        .refresh-btn:hover {
            transform: scale(1.1);
            box-shadow: 0 10px 40px rgba(255,0,128,0.6);
        }
        
        .empty-state {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .live-indicator {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 5px 12px;
            background: rgba(0,255,136,0.1);
            border-radius: 20px;
            font-size: 0.8rem;
            color: #00ff88;
        }
        
        .live-dot {
            width: 8px;
            height: 8px;
            background: #00ff88;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        
        ::-webkit-scrollbar {
            width: 6px;
        }
        
        ::-webkit-scrollbar-track {
            background: rgba(255,255,255,0.05);
        }
        
        ::-webkit-scrollbar-thumb {
            background: rgba(255,255,255,0.2);
            border-radius: 3px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🛡️ Threat Intelligence Dashboard</h1>
            <p class="subtitle">Decoy-Driven Threat Hunting System</p>
            <div class="live-indicator" style="margin-top: 15px;">
                <span class="live-dot"></span>
                Live Monitoring
            </div>
        </header>
        
        <div class="stats-grid">
            <div class="stat-card events">
                <div class="stat-value">{{ stats.total_events }}</div>
                <div class="stat-label">Total Events</div>
            </div>
            <div class="stat-card blocked">
                <div class="stat-value">{{ stats.blocked_count }}</div>
                <div class="stat-label">Blocked IPs</div>
            </div>
            <div class="stat-card profiles">
                <div class="stat-value">{{ stats.profile_count }}</div>
                <div class="stat-label">Threat Profiles</div>
            </div>
            <div class="stat-card alerts">
                <div class="stat-value">{{ stats.alert_count }}</div>
                <div class="stat-label">Alerts</div>
            </div>
        </div>
        
        <div class="panels">
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-icon blue">📊</div>
                    <h2>Severity Distribution</h2>
                </div>
                <div class="panel-content">
                    <div class="bar-chart">
                        {% set max_sev = [stats.severity_counts.MEDIUM, stats.severity_counts.HIGH, stats.severity_counts.CRITICAL]|max or 1 %}
                        <div class="bar-item">
                            <span class="bar-label">🟡 MEDIUM</span>
                            <div class="bar-wrapper">
                                <div class="bar" style="width: {{ (stats.severity_counts.MEDIUM / max_sev * 100)|int }}%; background: linear-gradient(90deg, #ffaa00, #ff8800);">
                                    {{ stats.severity_counts.MEDIUM }}
                                </div>
                            </div>
                        </div>
                        <div class="bar-item">
                            <span class="bar-label">🟠 HIGH</span>
                            <div class="bar-wrapper">
                                <div class="bar" style="width: {{ (stats.severity_counts.HIGH / max_sev * 100)|int }}%; background: linear-gradient(90deg, #ff6b00, #ff4400);">
                                    {{ stats.severity_counts.HIGH }}
                                </div>
                            </div>
                        </div>
                        <div class="bar-item">
                            <span class="bar-label">🔴 CRITICAL</span>
                            <div class="bar-wrapper">
                                <div class="bar" style="width: {{ (stats.severity_counts.CRITICAL / max_sev * 100)|int }}%; background: linear-gradient(90deg, #ff0044, #cc0033);">
                                    {{ stats.severity_counts.CRITICAL }}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-icon yellow">🎯</div>
                    <h2>Top Targeted Endpoints</h2>
                </div>
                <div class="panel-content">
                    <div class="bar-chart">
                        {% if stats.top_endpoints %}
                            {% set max_ep = stats.top_endpoints[0][1] or 1 %}
                            {% for endpoint, count in stats.top_endpoints %}
                            <div class="bar-item">
                                <span class="bar-label">{{ endpoint }}</span>
                                <div class="bar-wrapper">
                                    <div class="bar" style="width: {{ (count / max_ep * 100)|int }}%;">{{ count }}</div>
                                </div>
                            </div>
                            {% endfor %}
                        {% else %}
                            <div class="empty-state">No endpoint data yet</div>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>
        
        <div class="panels">
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-icon pink">📜</div>
                    <h2>Recent Decoy Hits</h2>
                </div>
                <div class="panel-content">
                    {% if logs %}
                        {% for log in logs[-20:]|reverse %}
                        <div class="log-entry {{ log.severity }}">
                            <div class="log-header">
                                <span class="log-endpoint">{{ log.endpoint }}</span>
                                <span class="log-time">{{ log.timestamp }}</span>
                            </div>
                            <div class="log-details">
                                <span class="severity-badge {{ log.severity }}">{{ log.severity }}</span>
                                <span>IP: {{ log.ip }}</span>
                                <span>{{ log.event }}</span>
                            </div>
                        </div>
                        {% endfor %}
                    {% else %}
                        <div class="empty-state">No decoy hits yet. Waiting for attackers...</div>
                    {% endif %}
                </div>
            </div>
            
            <div class="panel">
                <div class="panel-header">
                    <div class="panel-icon red">🚫</div>
                    <h2>Blocked Attackers</h2>
                </div>
                <div class="panel-content">
                    {% if blocked %}
                        {% for ip in blocked %}
                        <div class="blocked-ip">
                            <span class="blocked-icon">⛔</span>
                            <span>{{ ip }}</span>
                        </div>
                        {% endfor %}
                    {% else %}
                        <div class="empty-state">No blocked IPs yet</div>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
    
    <button class="refresh-btn" onclick="location.reload()" title="Refresh Dashboard">🔄</button>
    
    <script>
        // Auto-refresh every 10 seconds
        setTimeout(() => location.reload(), 10000);
    </script>
</body>
</html>
"""

@app.route("/")
def dashboard():
    logs = parse_logs()
    blocked = read_file_safe(BLOCKED_FILE)
    stats = get_stats()
    return render_template_string(DASHBOARD_HTML, logs=logs, blocked=blocked, stats=stats)

@app.route("/api/stats")
def api_stats():
    """API endpoint for real-time stats"""
    return jsonify(get_stats())

@app.route("/api/logs")
def api_logs():
    """API endpoint for logs"""
    return jsonify(parse_logs())

@app.route("/api/blocked")
def api_blocked():
    """API endpoint for blocked IPs"""
    return jsonify(read_file_safe(BLOCKED_FILE))

if __name__ == "__main__":
    print("🛡️ Threat Dashboard running at http://localhost:7001")
    app.run(host="0.0.0.0", port=7001, debug=True)
