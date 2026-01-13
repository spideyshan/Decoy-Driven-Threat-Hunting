from flask import Flask, render_template_string

app = Flask(__name__)

@app.route("/")
def home():
    with open("logs.txt") as f:
        logs = f.readlines()

    with open("blocked.txt") as b:
        blocked = b.readlines()

    html = """
    <h2>Threat Dashboard</h2>
    <h3>Decoy Hits</h3>
    <pre>{{logs}}</pre>

    <h3>Blocked Attackers</h3>
    <pre>{{blocked}}</pre>
    """
    return render_template_string(html, logs="".join(logs), blocked="".join(blocked))

app.run(host="0.0.0.0", port=7001)
