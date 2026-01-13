import time

blocked_ips = set()

print("Detection Engine Started...")

while True:
    with open("logs.txt", "r") as f:
        lines = f.readlines()

    for line in lines:
        if "DECOY HIT" in line:
            ip = line.split("|")[1].strip()

            if ip not in blocked_ips:
                blocked_ips.add(ip)

                with open("blocked.txt","a") as b:
                    b.write(ip + "\n")

                with open("profile.txt","a") as p:
                    p.write(f"IP: {ip} | Threat: Decoy Access | Status: Blocked\n")

                print("🚨 ATTACKER BLOCKED:", ip)
            

    time.sleep(5)
