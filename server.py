import socket
import json
import time
import threading
from collections import defaultdict, deque
from cryptography.fernet import Fernet   # 🔐 ADDED

# 🔐 SAME KEY
key = b'jhDE4dF3pk0TRdJGoCuHJzuuNoJl4C06rLZ39QCK13g='
cipher = Fernet(key)

HOST = "0.0.0.0"
PORT = 8888
QUERY_PORT = 8889

node_metrics = {}
node_history = defaultdict(lambda: deque(maxlen=100))
alert_log = []

ALERT_THRESHOLDS = {
    "cpu": 80.0,
    "memory": 85.0,
    "disk": 90.0
}

# -------- RECEIVE METRICS --------
def receive_metrics():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((HOST, PORT))

    print(f"[SERVER] Listening on {PORT}...")

    while True:
        data, addr = s.recvfrom(4096)

        try:
            # 🔐 DECRYPT (MODIFIED)
            decrypted = cipher.decrypt(data)
            payload = json.loads(decrypted.decode())
        except:
            continue

        node_id = payload.get("node_id", str(addr))
        metrics = payload.get("metrics", {})
        ts = payload.get("timestamp", time.time())

        node_metrics[node_id] = {
            **metrics,
            "_received": time.time()
        }

        node_history[node_id].append({
            "t": ts,
            **metrics
        })

        # ALERT CHECK
        for k, threshold in ALERT_THRESHOLDS.items():
            if k in metrics and metrics[k] > threshold:
                alert_log.append({
                    "time": time.ctime(),
                    "node": node_id,
                    "metric": k,
                    "value": metrics[k],
                    "threshold": threshold
                })
                print(f"ALERT: {node_id} {k}={metrics[k]}")

# -------- QUERY SERVER --------
def query_server():
    qs = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    qs.bind((HOST, QUERY_PORT))

    print(f"[QUERY] Listening on {QUERY_PORT}...")

    while True:
        data, addr = qs.recvfrom(1024)

        try:
            # 🔐 TRY DECRYPT (MODIFIED)
            decrypted = cipher.decrypt(data)
            cmd = json.loads(decrypted.decode())
        except:
            try:
                cmd = json.loads(data.decode())   # fallback
            except:
                continue

        if cmd.get("cmd") == "status":
            reply = {"nodes": node_metrics, "alert_count": len(alert_log)}

        elif cmd.get("cmd") == "alerts":
            reply = {"alerts": alert_log[-50:]}

        elif cmd.get("cmd") == "history":
            nid = cmd.get("node")
            reply = {"history": list(node_history.get(nid, []))}

        else:
            reply = {"error": "unknown command"}

        qs.sendto(json.dumps(reply).encode(), addr)

# -------- MAIN --------
threading.Thread(target=receive_metrics, daemon=True).start()
query_server()