from flask import Flask, render_template_string
import socket
import json
import time

app = Flask(__name__)

HOST = "127.0.0.1"
PORT = 8889

def query_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(2)
    try:
        s.sendto(json.dumps({"cmd": "status"}).encode(), (HOST, PORT))
        data, _ = s.recvfrom(65535)
        return json.loads(data.decode())
    except:
        return {"nodes": {}, "alert_count": 0}

@app.route("/")
def index():
    status = query_server()
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>System Monitoring Dashboard</title>
<meta http-equiv="refresh" content="5">
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Arial; background: #111; color: white; padding: 20px; }
h1 { color: cyan; margin-bottom: 12px; }
.card { background: #1e1e1e; padding: 15px; margin-bottom: 15px; border-radius: 10px; }
.live { color: lime; font-weight: bold; }
.stale { color: red; font-weight: bold; }
.bar-container { background: #333; border-radius: 5px; height: 20px; margin-bottom: 10px; }
.bar { height: 20px; border-radius: 5px; }
.small { color: #aaa; font-size: 13px; }
p { margin-bottom: 4px; }
.section { color: #888; font-size: 11px; text-transform: uppercase; letter-spacing: 1px; margin: 12px 0 6px; }
</style>
</head>
<body>

<h1>System Health Monitoring Dashboard</h1>

{% if data.error %}
    <h3 style="color:red;">Error: {{ data.error }}</h3>
{% else %}

<p><b>Nodes Online:</b> {{ data.nodes|length }}</p>
<p><b>Total Alerts Fired:</b> {{ data.alert_count }}</p>
<p class="small">Refreshed: {{ now }}</p>
<hr style="border-color:#333; margin:12px 0;">

{% for nid, m in data.nodes.items() %}
<div class="card">

    {% set age = current_time - m._received if m._received else 999 %}
    {% if age > 15 %}
        <div class="stale">[STALE]</div>
    {% else %}
        <div class="live">[LIVE]</div>
    {% endif %}

    <h3>{{ nid }}</h3>
    <p class="small">Last seen {{ age|int }} seconds ago</p>

    <p class="section">── CPU ──</p>

    <p>CPU {{ m.cpu }}%</p>
    <div class="bar-container">
        <div class="bar" style="width:{{ m.cpu }}%; background:{% if m.cpu < 60 %}lime{% elif m.cpu < 80 %}orange{% else %}red{% endif %};"></div>
    </div>

    {% if m.cpu_freq_mhz %}<p>CPU Freq: {{ m.cpu_freq_mhz|int }} MHz</p>{% endif %}
    {% if m.load_avg_1m %}<p>Load Avg (1m): {{ m.load_avg_1m }}</p>{% endif %}
    {% if m.cpu_per_core %}
        <p class="small">Per core: 
        {% for c in m.cpu_per_core %}{{ c }}%{% if not loop.last %} | {% endif %}{% endfor %}
        </p>
    {% endif %}

    <p class="section">── Memory ──</p>

    <p>Memory {{ m.memory }}%{% if m.memory_used_mb %} ({{ m.memory_used_mb }} / {{ m.memory_total_mb }} MB){% endif %}</p>
    <div class="bar-container">
        <div class="bar" style="width:{{ m.memory }}%; background:{% if m.memory < 60 %}lime{% elif m.memory < 85 %}orange{% else %}red{% endif %};"></div>
    </div>

    {% if m.swap_percent %}
    <p>Swap {{ m.swap_percent }}%</p>
    <div class="bar-container">
        <div class="bar" style="width:{{ m.swap_percent }}%; background:{% if m.swap_percent < 50 %}lime{% elif m.swap_percent < 80 %}orange{% else %}red{% endif %};"></div>
    </div>
    {% endif %}

    <p class="section">── Disk ──</p>

    <p>Disk {{ m.disk }}%{% if m.disk_used_gb %} ({{ m.disk_used_gb }} / {{ m.disk_total_gb }} GB){% endif %}</p>
    <div class="bar-container">
        <div class="bar" style="width:{{ m.disk }}%; background:{% if m.disk < 75 %}lime{% elif m.disk < 90 %}orange{% else %}red{% endif %};"></div>
    </div>

    <p class="section">── Network ──</p>

    {% if m.upload_kb %}
        <p>Network ↑ {{ m.upload_kb }} KB/s  ↓ {{ m.download_kb }} KB/s</p>
    {% endif %}
    {% if m.net_sent_mb %}<p>Total ↑ {{ m.net_sent_mb }} MB  ↓ {{ m.net_recv_mb }} MB</p>{% endif %}
    {% if m.net_packets_sent %}<p>Packets ↑ {{ m.net_packets_sent }}  ↓ {{ m.net_packets_recv }}</p>{% endif %}
    {% if m.net_errors_in is not none %}<p>Errors in: {{ m.net_errors_in }}  out: {{ m.net_errors_out }}</p>{% endif %}

    <p class="section">── System ──</p>

    {% if m.temperature %}
    <p>Temperature: <span style="color:{% if m.temperature > 75 %}red{% elif m.temperature > 60 %}orange{% else %}lime{% endif %};">{{ m.temperature }} °C</span></p>
    <div class="bar-container">
        <div class="bar" style="width:{{ m.temperature }}%; background:{% if m.temperature < 60 %}lime{% elif m.temperature < 75 %}orange{% else %}red{% endif %};"></div>
    </div>
    {% endif %}

    <p>Processes: {{ m.process_count }}</p>

    {% if m.uptime_seconds %}
        <p>Uptime: {{ (m.uptime_seconds // 3600) }}h {{ ((m.uptime_seconds % 3600) // 60) }}m</p>
    {% endif %}

    {% if m.battery_percent %}
        <p>Battery: {{ m.battery_percent }}% {% if m.battery_plugged %}(Charging){% else %}(On battery){% endif %}</p>
        <div class="bar-container">
            <div class="bar" style="width:{{ m.battery_percent }}%; background:{% if m.battery_percent > 50 %}lime{% elif m.battery_percent > 20 %}orange{% else %}red{% endif %};"></div>
        </div>
    {% endif %}

</div>
{% endfor %}

{% endif %}
</body>
</html>
""", data=status, now=time.strftime("%H:%M:%S"), current_time=time.time())

if __name__ == "__main__":
    app.run(port=5000)