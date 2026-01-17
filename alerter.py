"""
Alerter Module - Real-time threat alerting system
Sends alerts for critical security events
"""

import os
import sys
from datetime import datetime

ALERTS_FILE = "alerts.txt"

# ANSI color codes for terminal output
class Colors:
    RESET = "\033[0m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    BLINK = "\033[5m"

def get_severity_color(severity):
    """Get color based on severity level"""
    colors = {
        "LOW": Colors.GREEN,
        "MEDIUM": Colors.YELLOW,
        "HIGH": Colors.MAGENTA,
        "CRITICAL": Colors.RED + Colors.BOLD
    }
    return colors.get(severity, Colors.RESET)

def send_alert(severity, message, ip=None, endpoint=None, attack_type=None):
    """
    Send an alert through multiple channels
    
    Args:
        severity: LOW, MEDIUM, HIGH, CRITICAL
        message: Alert message
        ip: Attacker IP address
        endpoint: Targeted endpoint
        attack_type: Type of attack detected
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Build alert details
    details = []
    if ip:
        details.append(f"IP: {ip}")
    if endpoint:
        details.append(f"Endpoint: {endpoint}")
    if attack_type:
        details.append(f"Attack: {attack_type}")
    details_str = " | ".join(details)
    
    # Format the alert
    alert_line = f"[{timestamp}] [{severity}] {message}"
    if details_str:
        alert_line += f" | {details_str}"
    
    # 1. Log to alerts file
    with open(ALERTS_FILE, "a") as f:
        f.write(alert_line + "\n")
        f.flush()
    
    # 2. Console output with colors
    color = get_severity_color(severity)
    icon = get_severity_icon(severity)
    
    console_alert = f"{color}{icon} [{severity}]{Colors.RESET} {message}"
    if details_str:
        console_alert += f"\n   {Colors.CYAN}└─ {details_str}{Colors.RESET}"
    
    print(console_alert)
    
    # 3. System beep for critical alerts
    if severity == "CRITICAL":
        try:
            # Cross-platform beep
            if sys.platform == "darwin":  # macOS
                os.system('afplay /System/Library/Sounds/Sosumi.aiff &')
            elif sys.platform == "linux":
                os.system('paplay /usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga 2>/dev/null &')
            else:
                print("\a")  # Terminal bell
        except:
            print("\a")  # Fallback to terminal bell

def get_severity_icon(severity):
    """Get emoji icon based on severity"""
    icons = {
        "LOW": "ℹ️ ",
        "MEDIUM": "⚠️ ",
        "HIGH": "🔶",
        "CRITICAL": "🚨"
    }
    return icons.get(severity, "📢")

# Pre-defined alert types for common scenarios
def alert_credential_attack(ip, endpoint, username=None):
    """Alert for credential stuffing/brute force attempts"""
    msg = f"Credential attack detected"
    if username:
        msg += f" (user: {username})"
    send_alert("CRITICAL", msg, ip=ip, endpoint=endpoint, attack_type="CredentialAttack")

def alert_reconnaissance(ip, endpoints_hit):
    """Alert for reconnaissance/scanning activity"""
    msg = f"Reconnaissance detected - {endpoints_hit} endpoints probed"
    send_alert("MEDIUM", msg, ip=ip, attack_type="Reconnaissance")

def alert_lateral_movement(ip, endpoint_pattern):
    """Alert for potential lateral movement"""
    msg = f"Lateral movement pattern detected"
    send_alert("HIGH", msg, ip=ip, endpoint=endpoint_pattern, attack_type="LateralMovement")

def alert_blocked_ip(ip, risk_score, attack_type):
    """Alert when an IP is blocked"""
    msg = f"IP BLOCKED - Risk score: {risk_score}"
    send_alert("CRITICAL", msg, ip=ip, attack_type=attack_type)

def alert_database_probe(ip, endpoint):
    """Alert for database access attempts"""
    msg = "Database access attempt detected"
    send_alert("CRITICAL", msg, ip=ip, endpoint=endpoint, attack_type="DatabaseProbe")

def alert_file_probe(ip, file_path):
    """Alert for sensitive file access attempts"""
    msg = f"Sensitive file probe: {file_path}"
    send_alert("CRITICAL", msg, ip=ip, endpoint=file_path, attack_type="FileProbe")

def alert_burst_attack(ip, hits_per_second):
    """Alert for rapid-fire attack bursts"""
    msg = f"Burst attack detected - {hits_per_second:.1f} hits/sec"
    send_alert("HIGH", msg, ip=ip, attack_type="BurstAttack")

def alert_attack_chain(ip, chain_pattern):
    """Alert for multi-stage attack chains"""
    msg = f"Attack chain detected: {chain_pattern}"
    send_alert("CRITICAL", msg, ip=ip, attack_type="AttackChain")


# Test alerts when run directly
if __name__ == "__main__":
    print(f"\n{Colors.BOLD}🔔 Alert System Test{Colors.RESET}\n")
    print("-" * 50)
    
    send_alert("LOW", "Test low severity alert", ip="192.168.1.1")
    send_alert("MEDIUM", "Test medium severity alert", ip="192.168.1.2", endpoint="/admin")
    send_alert("HIGH", "Test high severity alert", ip="192.168.1.3", attack_type="Reconnaissance")
    send_alert("CRITICAL", "Test critical severity alert", ip="192.168.1.4", endpoint="/api/admin", attack_type="CredentialAttack")
    
    print("-" * 50)
    print(f"\n✅ Alerts logged to {ALERTS_FILE}")
