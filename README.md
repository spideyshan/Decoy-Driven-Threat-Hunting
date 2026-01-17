# Decoy-Driven Threat Hunting System

A multi-layered honeypot system designed to detect, profile, and block malicious actors through deception.

## 🏗️ Architecture

```
                    ┌─────────────────┐
                    │   Attacker      │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼                             ▼
   ┌─────────────────────┐      ┌─────────────────────┐
   │  Decoy Server :6000 │      │  Real Server :5001  │
   │  (6-Layer Honeypot) │      │  (Legit service)    │
   └──────────┬──────────┘      └─────────────────────┘
              │
              ▼ logs.txt
   ┌─────────────────────┐
   │  detector.py        │──▶ profile.txt
   │  (Threat Engine)    │──▶ blocked.txt
   │                     │──▶ alerts.txt
   └──────────┬──────────┘
              │ alerter.py
              ▼
   ┌─────────────────────┐
   │  dashboard.py :7001 │
   │  (Real-time UI)     │
   └─────────────────────┘
```

## 🚀 Quick Start

```bash
# Terminal 1: Start decoy honeypot server
python decoy_server.py

# Terminal 2: Start threat intelligence engine
python detector.py

# Terminal 3: Start dashboard (optional)
python dashboard.py

# Open http://localhost:7001 to view the dashboard
```

## 📁 Components

| File | Description | Port |
|------|-------------|------|
| `decoy_server.py` | 6-layer honeypot with 40+ trap endpoints | 6000 |
| `real_server.py` | Simulated production server | 5001 |
| `detector.py` | Threat intelligence with behavioral analysis | - |
| `alerter.py` | Real-time alerting module (console + sound) | - |
| `dashboard.py` | Modern dark-themed monitoring UI | 7001 |
| `evaluation.py` | Comprehensive security metrics | - |

## 🕸️ Decoy Layers

| Layer | Type | Example Endpoints |
|-------|------|-------------------|
| 1 | Application | `/admin`, `/backup`, `/wp-admin` |
| 2 | API | `/api/admin`, `/graphql`, `/api/token` |
| 3 | Credential | `/login`, `/auth`, `/fake-key` |
| 4 | Database | `/phpmyadmin`, `/db/export`, `/adminer` |
| 5 | File System | `/.env`, `/wp-config.php`, `/backup.sql` |
| 6 | Vulnerability | `/cgi-bin/*`, `/shell`, `/xmlrpc.php` |

## 🧠 Detection Features

- **Burst Detection**: Identifies rapid-fire attacks (>3 hits in 5s)
- **Attack Chain Recognition**: Detects multi-stage attack patterns
- **Lateral Movement Detection**: Flags attackers probing multiple endpoints
- **Dynamic Risk Scoring**: 0-100 score based on behavior
- **Auto-Blocking**: Blocks IPs with risk score ≥70

## 📊 Metrics & Evaluation

Run `python evaluation.py` to generate:
- Precision, Recall, F1 Score
- MTTD (Mean Time to Detect)
- Attack type distribution
- Hourly attack patterns
- Top targeted endpoints

## 🔔 Alerting

Alerts are sent via:
- **Console**: Color-coded output with severity icons
- **Sound**: System alert for CRITICAL events
- **File**: Logged to `alerts.txt`

## 🧪 Test the System

```bash
# Simulate attacks
curl http://localhost:6000/admin
curl http://localhost:6000/api/token
curl http://localhost:6000/phpmyadmin
curl http://localhost:6000/.env
curl -X POST http://localhost:6000/login -d "username=admin&password=test"
```

## 📈 Output Files

| File | Description |
|------|-------------|
| `logs.txt` | All decoy hit events |
| `profile.txt` | Attacker profiles with risk scores |
| `blocked.txt` | Auto-blocked IP addresses |
| `alerts.txt` | Alert history |
| `results.txt` | Evaluation metrics report |
