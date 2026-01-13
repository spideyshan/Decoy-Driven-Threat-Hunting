import time
from collections import defaultdict

LOG_FILE = "logs.txt"
PROFILE_FILE = "profile.txt"
BLOCKED_FILE = "blocked.txt"

RECON_THRESHOLD = 4
CRED_THRESHOLD = 2
LATERAL_THRESHOLD = 3

activity = defaultdict(list)
blocked = set()
last_processed = 0

def calculate_risk(freq, attack_type):
    base = {"Reconnaissance":40, "CredentialAttack":70,
            "LateralMovement":80, "Persistence":60}
    return min(100, base[attack_type] + freq * 5)

print("🧠 Threat Intelligence Engine Running...")

while True:
    with open(LOG_FILE) as f:
        lines = f.readlines()

    new_lines = lines[last_processed:]
    last_processed = len(lines)

    for line in new_lines:
        parts = line.strip().split("|")
        ip = parts[3].strip()
        event = parts[4]

        activity[ip].append(event)
        freq = len(activity[ip])

        if "CREDENTIAL" in event:
            attack = "CredentialAttack"
        elif freq >= LATERAL_THRESHOLD:
            attack = "LateralMovement"
        elif freq >= RECON_THRESHOLD:
            attack = "Reconnaissance"
        else:
            continue


        risk = calculate_risk(freq, attack)

        with open(PROFILE_FILE, "a") as p:
            p.write(f"{ip} | {attack} | Risk:{risk}\n")
            p.flush()

        if risk >= 70 and ip not in blocked:
            blocked.add(ip)
            with open(BLOCKED_FILE, "a") as b:
                b.write(ip + "\n")
                b.flush()
            print(f"🚨 BLOCKED {ip} | {attack} | Risk:{risk}")

    time.sleep(5)
