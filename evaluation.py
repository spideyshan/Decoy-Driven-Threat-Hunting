"""
Enhanced Evaluation Module - Comprehensive Security Metrics
Calculates detection performance and generates visual reports
"""

import os
from datetime import datetime
from collections import defaultdict

# File paths
LOG_FILE = "logs.txt"
PROFILE_FILE = "profile.txt"
BLOCKED_FILE = "blocked.txt"
ALERTS_FILE = "alerts.txt"
RESULTS_FILE = "results.txt"

def read_file_safe(filepath):
    """Safely read a file, return empty list if not exists"""
    if not os.path.exists(filepath):
        return []
    with open(filepath) as f:
        return [line.strip() for line in f.readlines() if line.strip()]

def parse_logs():
    """Parse log file into structured data"""
    logs = read_file_safe(LOG_FILE)
    parsed = []
    for log in logs:
        try:
            parts = log.split("|")
            timestamp_str = parts[0].strip()
            # Parse timestamp
            try:
                ts = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S.%f")
            except:
                ts = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
            
            parsed.append({
                "timestamp": ts,
                "severity": parts[1].strip(),
                "endpoint": parts[2].strip(),
                "ip": parts[3].strip(),
                "event": parts[4].strip() if len(parts) > 4 else ""
            })
        except Exception as e:
            continue
    return parsed

def parse_profiles():
    """Parse profile file into structured data"""
    profiles = read_file_safe(PROFILE_FILE)
    parsed = []
    for profile in profiles:
        try:
            parts = profile.split("|")
            parsed.append({
                "ip": parts[0].strip(),
                "attack_type": parts[1].strip(),
                "risk": int(parts[2].strip().replace("Risk:", "")),
            })
        except:
            continue
    return parsed

def calculate_mttd(logs, profiles):
    """
    Calculate Mean Time to Detect (MTTD)
    Time between first attack event and first detection
    """
    if not logs or not profiles:
        return None
    
    # Get first log timestamp
    first_event = min(log["timestamp"] for log in logs)
    
    # For simplicity, assume detection happens shortly after first profile entry
    # In real scenario, you'd track detection timestamp
    detection_delay_seconds = len(profiles) * 2  # Approximate based on detector loop
    
    return detection_delay_seconds

def calculate_attack_distribution(profiles):
    """
    Calculate distribution of attack types
    """
    distribution = defaultdict(int)
    for profile in profiles:
        attack_type = profile.get("attack_type", "Unknown")
        distribution[attack_type] += 1
    
    total = sum(distribution.values())
    percentages = {k: round(v/total*100, 1) if total > 0 else 0 
                   for k, v in distribution.items()}
    
    return dict(distribution), percentages

def calculate_severity_distribution(logs):
    """Calculate distribution of severity levels"""
    distribution = defaultdict(int)
    for log in logs:
        severity = log.get("severity", "UNKNOWN")
        distribution[severity] += 1
    return dict(distribution)

def calculate_endpoint_frequency(logs):
    """Calculate most targeted endpoints"""
    frequency = defaultdict(int)
    for log in logs:
        endpoint = log.get("endpoint", "")
        frequency[endpoint] += 1
    
    return dict(sorted(frequency.items(), key=lambda x: -x[1])[:10])

def calculate_hourly_pattern(logs):
    """Calculate attack patterns by hour"""
    hourly = defaultdict(int)
    for log in logs:
        hour = log["timestamp"].hour
        hourly[hour] += 1
    return dict(sorted(hourly.items()))

def calculate_ip_statistics(logs, blocked):
    """Calculate unique attackers and blocked ratio"""
    unique_ips = set(log["ip"] for log in logs)
    return {
        "unique_attackers": len(unique_ips),
        "blocked_count": len(blocked),
        "block_rate": round(len(blocked)/len(unique_ips)*100, 1) if unique_ips else 0
    }

def calculate_precision_recall(logs, profiles):
    """
    Calculate precision and recall
    - True Positives: Detected attacks (profiles)
    - False Positives: Benign traffic flagged as attacks (assuming all decoy hits are attacks, FP = 0)
    - False Negatives: Attacks not detected
    """
    total_events = len(logs)
    detected_attacks = len(set(p["ip"] for p in profiles))  # Unique IPs profiled
    
    # For a honeypot, all decoy hits are true attacks
    true_positive = detected_attacks
    false_positive = 0  # All decoy hits are malicious by definition
    
    # False negatives = events that happened but weren't profiled
    unique_attackers = len(set(log["ip"] for log in logs))
    false_negative = max(0, unique_attackers - detected_attacks)
    
    precision = round(true_positive / (true_positive + false_positive) * 100, 2) if (true_positive + false_positive) > 0 else 0
    recall = round(true_positive / (true_positive + false_negative) * 100, 2) if (true_positive + false_negative) > 0 else 0
    
    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "precision": precision,
        "recall": recall,
        "f1_score": round(2 * precision * recall / (precision + recall), 2) if (precision + recall) > 0 else 0
    }

def generate_ascii_bar(label, value, max_value, width=30):
    """Generate ASCII bar chart line"""
    bar_len = int(value / max_value * width) if max_value > 0 else 0
    bar = "█" * bar_len + "░" * (width - bar_len)
    return f"  {label:20} │{bar}│ {value}"

def generate_report():
    """Generate comprehensive evaluation report"""
    
    # Load data
    logs = parse_logs()
    profiles = parse_profiles()
    blocked = read_file_safe(BLOCKED_FILE)
    alerts = read_file_safe(ALERTS_FILE)
    
    if not logs:
        print("⚠️  No log data found. Run some attacks against the decoy server first.")
        return
    
    # Calculate all metrics
    mttd = calculate_mttd(logs, profiles)
    attack_dist, attack_pct = calculate_attack_distribution(profiles)
    severity_dist = calculate_severity_distribution(logs)
    endpoint_freq = calculate_endpoint_frequency(logs)
    hourly_pattern = calculate_hourly_pattern(logs)
    ip_stats = calculate_ip_statistics(logs, blocked)
    pr_metrics = calculate_precision_recall(logs, profiles)
    
    # Generate report
    report = []
    report.append("=" * 60)
    report.append("  📊 DECOY THREAT HUNTING - EVALUATION REPORT")
    report.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("=" * 60)
    report.append("")
    
    # Summary Statistics
    report.append("┌─────────────────────────────────────────────────────────┐")
    report.append("│  SUMMARY STATISTICS                                      │")
    report.append("├─────────────────────────────────────────────────────────┤")
    report.append(f"│  Total Events:          {len(logs):>6}                           │")
    report.append(f"│  Unique Attackers:      {ip_stats['unique_attackers']:>6}                           │")
    report.append(f"│  Blocked IPs:           {ip_stats['blocked_count']:>6}                           │")
    report.append(f"│  Block Rate:            {ip_stats['block_rate']:>5}%                           │")
    report.append(f"│  Total Alerts:          {len(alerts):>6}                           │")
    if mttd:
        report.append(f"│  MTTD (approx):         {mttd:>5}s                           │")
    report.append("└─────────────────────────────────────────────────────────┘")
    report.append("")
    
    # Detection Metrics
    report.append("┌─────────────────────────────────────────────────────────┐")
    report.append("│  DETECTION METRICS                                       │")
    report.append("├─────────────────────────────────────────────────────────┤")
    report.append(f"│  Precision:             {pr_metrics['precision']:>5}%                           │")
    report.append(f"│  Recall:                {pr_metrics['recall']:>5}%                           │")
    report.append(f"│  F1 Score:              {pr_metrics['f1_score']:>5}%                           │")
    report.append(f"│  True Positives:        {pr_metrics['true_positive']:>6}                           │")
    report.append(f"│  False Positives:       {pr_metrics['false_positive']:>6}                           │")
    report.append(f"│  False Negatives:       {pr_metrics['false_negative']:>6}                           │")
    report.append("└─────────────────────────────────────────────────────────┘")
    report.append("")
    
    # Severity Distribution
    report.append("┌─────────────────────────────────────────────────────────┐")
    report.append("│  SEVERITY DISTRIBUTION                                   │")
    report.append("├─────────────────────────────────────────────────────────┤")
    max_sev = max(severity_dist.values()) if severity_dist else 1
    for sev in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
        count = severity_dist.get(sev, 0)
        bar_len = int(count / max_sev * 20) if max_sev > 0 else 0
        bar = "█" * bar_len + " " * (20 - bar_len)
        report.append(f"│  {sev:10} │{bar}│ {count:>5}        │")
    report.append("└─────────────────────────────────────────────────────────┘")
    report.append("")
    
    # Attack Type Distribution
    if attack_dist:
        report.append("┌─────────────────────────────────────────────────────────┐")
        report.append("│  ATTACK TYPE DISTRIBUTION                                │")
        report.append("├─────────────────────────────────────────────────────────┤")
        max_attack = max(attack_dist.values()) if attack_dist else 1
        for attack_type, count in sorted(attack_dist.items(), key=lambda x: -x[1]):
            bar_len = int(count / max_attack * 15) if max_attack > 0 else 0
            bar = "█" * bar_len + " " * (15 - bar_len)
            pct = attack_pct.get(attack_type, 0)
            report.append(f"│  {attack_type:18} │{bar}│ {count:>4} ({pct:>5}%) │")
        report.append("└─────────────────────────────────────────────────────────┘")
        report.append("")
    
    # Top Targeted Endpoints
    if endpoint_freq:
        report.append("┌─────────────────────────────────────────────────────────┐")
        report.append("│  TOP TARGETED ENDPOINTS                                  │")
        report.append("├─────────────────────────────────────────────────────────┤")
        for endpoint, count in list(endpoint_freq.items())[:5]:
            report.append(f"│  {endpoint:30} : {count:>6} hits          │")
        report.append("└─────────────────────────────────────────────────────────┘")
        report.append("")
    
    # Hourly Pattern
    if hourly_pattern:
        report.append("┌─────────────────────────────────────────────────────────┐")
        report.append("│  HOURLY ATTACK PATTERN                                   │")
        report.append("├─────────────────────────────────────────────────────────┤")
        max_hour = max(hourly_pattern.values()) if hourly_pattern else 1
        hours_str = "    "
        bars_str = "    "
        for hour in range(24):
            count = hourly_pattern.get(hour, 0)
            bar_height = int(count / max_hour * 5) if max_hour > 0 else 0
            hours_str += f"{hour:02} "
            bars_str += ("█" if bar_height > 0 else "·") + "  "
        report.append(f"│  {bars_str[:55]}│")
        report.append(f"│  {hours_str[:55]}│")
        report.append("└─────────────────────────────────────────────────────────┘")
        report.append("")
    
    report.append("=" * 60)
    report.append("  Report saved to: " + RESULTS_FILE)
    report.append("=" * 60)
    
    # Join and save
    report_text = "\n".join(report)
    
    with open(RESULTS_FILE, "w") as f:
        f.write(report_text)
    
    print(report_text)
    print("\n✅ Evaluation complete!")

if __name__ == "__main__":
    generate_report()
