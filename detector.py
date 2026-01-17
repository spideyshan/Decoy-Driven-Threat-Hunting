"""
Threat Intelligence Engine - Advanced Behavioral Analysis
Detects and profiles attackers based on decoy interactions
"""

import time
from datetime import datetime, timedelta
from collections import defaultdict
import alerter

# File paths
LOG_FILE = "logs.txt"
PROFILE_FILE = "profile.txt"
BLOCKED_FILE = "blocked.txt"

# Detection thresholds
RECON_THRESHOLD = 4          # Hits before flagging as reconnaissance
CRED_THRESHOLD = 2           # Credential attempts before alert
LATERAL_THRESHOLD = 3        # Different endpoints before lateral movement flag
BURST_WINDOW_SECONDS = 5     # Time window for burst detection
BURST_THRESHOLD = 3          # Hits within window = burst attack
RISK_BLOCK_THRESHOLD = 70    # Risk score to auto-block

# Attack chain patterns (ordered sequences that indicate sophisticated attacks)
ATTACK_CHAINS = {
    "recon_to_exploit": ["/robots.txt", "/admin", "/api/admin"],
    "credential_spray": ["/login", "/signin", "/auth"],
    "db_exfil": ["/phpmyadmin", "/db/export", "/backup.sql"],
    "config_hunt": ["/.env", "/wp-config.php", "/.git/config"],
}

# Base risk scores by attack type
BASE_RISK_SCORES = {
    "Reconnaissance": 40,
    "CredentialAttack": 70,
    "LateralMovement": 80,
    "Persistence": 60,
    "DatabaseProbe": 85,
    "FileProbe": 75,
    "BurstAttack": 65,
    "AttackChain": 90,
}

# Activity tracking per IP
class AttackerProfile:
    def __init__(self, ip):
        self.ip = ip
        self.events = []           # List of (timestamp, event, endpoint)
        self.endpoints_hit = set()
        self.attack_types = []
        self.risk_score = 0
        self.is_blocked = False
        self.first_seen = None
        self.last_seen = None

    def add_event(self, timestamp, event, endpoint):
        """Add a new event to this attacker's profile"""
        if not self.first_seen:
            self.first_seen = timestamp
        self.last_seen = timestamp
        self.events.append((timestamp, event, endpoint))
        self.endpoints_hit.add(endpoint)

    def get_hits_in_window(self, window_seconds):
        """Count hits within the last N seconds"""
        now = datetime.now()
        window_start = now - timedelta(seconds=window_seconds)
        return sum(1 for ts, _, _ in self.events 
                   if isinstance(ts, datetime) and ts > window_start)

    def check_attack_chain(self):
        """Check if attacker's path matches known attack chains"""
        recent_endpoints = [ep for _, _, ep in self.events[-10:]]
        
        for chain_name, pattern in ATTACK_CHAINS.items():
            pattern_idx = 0
            for endpoint in recent_endpoints:
                if pattern_idx < len(pattern) and pattern[pattern_idx] in endpoint:
                    pattern_idx += 1
            if pattern_idx >= len(pattern):
                return chain_name
        return None

# Global tracking
profiles = {}  # ip -> AttackerProfile
blocked_ips = set()
last_processed_line = 0

def parse_timestamp(ts_str):
    """Parse timestamp from log line"""
    try:
        return datetime.strptime(ts_str.strip(), "%Y-%m-%d %H:%M:%S.%f")
    except:
        try:
            return datetime.strptime(ts_str.strip(), "%Y-%m-%d %H:%M:%S")
        except:
            return datetime.now()

def calculate_risk(profile, attack_type):
    """
    Calculate risk score based on:
    - Base score for attack type
    - Frequency multiplier
    - Endpoint diversity
    - Time-based factors
    """
    base = BASE_RISK_SCORES.get(attack_type, 50)
    
    # Frequency multiplier (more hits = higher risk)
    freq_multiplier = min(len(profile.events) * 3, 30)
    
    # Endpoint diversity (hitting many endpoints = higher risk)
    diversity_bonus = min(len(profile.endpoints_hit) * 2, 20)
    
    # Burst penalty (rapid attacks = higher risk)
    burst_hits = profile.get_hits_in_window(BURST_WINDOW_SECONDS)
    burst_penalty = burst_hits * 5 if burst_hits >= BURST_THRESHOLD else 0
    
    # Calculate final score (cap at 100)
    risk = min(100, base + freq_multiplier + diversity_bonus + burst_penalty)
    
    return risk

def classify_attack(profile, event):
    """Classify the type of attack based on behavior patterns"""
    freq = len(profile.events)
    event_upper = event.upper()
    
    # Check for credential attacks (highest priority)
    if "CREDENTIAL" in event_upper or "LOGIN" in event_upper:
        return "CredentialAttack"
    
    # Check for database probes
    if "DATABASE" in event_upper or "DB_" in event_upper or "PHPMYADMIN" in event_upper:
        return "DatabaseProbe"
    
    # Check for file system probes
    if "ENV_FILE" in event_upper or "CONFIG_FILE" in event_upper or "BACKUP_FILE" in event_upper:
        return "FileProbe"
    
    # Check for burst attacks
    if profile.get_hits_in_window(BURST_WINDOW_SECONDS) >= BURST_THRESHOLD:
        return "BurstAttack"
    
    # Check for attack chains
    chain = profile.check_attack_chain()
    if chain:
        return "AttackChain"
    
    # Check for lateral movement (many different endpoints)
    if len(profile.endpoints_hit) >= LATERAL_THRESHOLD:
        return "LateralMovement"
    
    # Default to reconnaissance for early-stage probing
    if freq >= RECON_THRESHOLD:
        return "Reconnaissance"
    
    return None

def block_ip(ip, risk, attack_type):
    """Block an IP and log it"""
    if ip in blocked_ips:
        return
    
    blocked_ips.add(ip)
    profiles[ip].is_blocked = True
    
    with open(BLOCKED_FILE, "a") as f:
        f.write(f"{ip}\n")
        f.flush()
    
    # Send alert
    alerter.alert_blocked_ip(ip, risk, attack_type)

def save_profile(ip, attack_type, risk):
    """Save attacker profile to file"""
    with open(PROFILE_FILE, "a") as f:
        f.write(f"{ip} | {attack_type} | Risk:{risk} | Time:{datetime.now()}\n")
        f.flush()

def process_log_line(line):
    """Process a single log line and update threat intelligence"""
    try:
        parts = line.strip().split("|")
        if len(parts) < 5:
            return
        
        timestamp_str = parts[0].strip()
        severity = parts[1].strip()
        endpoint = parts[2].strip()
        ip = parts[3].strip()
        event = parts[4].strip()
        
        timestamp = parse_timestamp(timestamp_str)
        
        # Create or get attacker profile
        if ip not in profiles:
            profiles[ip] = AttackerProfile(ip)
        
        profile = profiles[ip]
        profile.add_event(timestamp, event, endpoint)
        
        # Skip if already blocked
        if profile.is_blocked:
            return
        
        # Classify the attack
        attack_type = classify_attack(profile, event)
        
        if not attack_type:
            return
        
        # Calculate risk
        risk = calculate_risk(profile, attack_type)
        profile.risk_score = risk
        
        # Save profile update
        save_profile(ip, attack_type, risk)
        
        # Send appropriate alerts based on attack type
        if attack_type == "CredentialAttack":
            alerter.alert_credential_attack(ip, endpoint)
        elif attack_type == "DatabaseProbe":
            alerter.alert_database_probe(ip, endpoint)
        elif attack_type == "FileProbe":
            alerter.alert_file_probe(ip, endpoint)
        elif attack_type == "BurstAttack":
            hits = profile.get_hits_in_window(BURST_WINDOW_SECONDS)
            alerter.alert_burst_attack(ip, hits / BURST_WINDOW_SECONDS)
        elif attack_type == "AttackChain":
            chain = profile.check_attack_chain()
            alerter.alert_attack_chain(ip, chain)
        elif attack_type == "LateralMovement":
            alerter.alert_lateral_movement(ip, f"{len(profile.endpoints_hit)} endpoints")
        elif attack_type == "Reconnaissance":
            alerter.alert_reconnaissance(ip, len(profile.events))
        
        # Auto-block if risk exceeds threshold
        if risk >= RISK_BLOCK_THRESHOLD:
            block_ip(ip, risk, attack_type)
            
    except Exception as e:
        print(f"Error processing line: {e}")

def main():
    """Main detection loop"""
    global last_processed_line
    
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║  🧠 THREAT INTELLIGENCE ENGINE                                ║
║  Advanced Behavioral Analysis System                          ║
╠══════════════════════════════════════════════════════════════╣
║  Features:                                                    ║
║  • Burst detection (>{BURST_THRESHOLD} hits in {BURST_WINDOW_SECONDS}s)                         ║
║  • Attack chain recognition                                   ║
║  • Lateral movement detection                                 ║
║  • Dynamic risk scoring                                       ║
║  • Auto-blocking (risk >= {RISK_BLOCK_THRESHOLD})                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    print("👁️  Monitoring logs for threats...\n")
    
    while True:
        try:
            with open(LOG_FILE) as f:
                lines = f.readlines()
            
            # Process only new lines
            new_lines = lines[last_processed_line:]
            last_processed_line = len(lines)
            
            for line in new_lines:
                if line.strip():
                    process_log_line(line)
            
            time.sleep(2)  # Check every 2 seconds
            
        except FileNotFoundError:
            print(f"⏳ Waiting for {LOG_FILE} to be created...")
            time.sleep(5)
        except KeyboardInterrupt:
            print("\n\n👋 Shutting down Threat Intelligence Engine...")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
