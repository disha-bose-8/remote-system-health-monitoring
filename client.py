import socket
import json
import time
import sys
import psutil
from cryptography.fernet import Fernet   # 🔐 ADDED

# 🔐 KEY (same in server)
key = b'jhDE4dF3pk0TRdJGoCuHJzuuNoJl4C06rLZ39QCK13g='
cipher = Fernet(key)

# -------- CONFIG --------
node_id = sys.argv[1] if len(sys.argv) > 1 else "node1"
PROXY_HOST = "127.0.0.1"
PROXY_PORT = 7777

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
print(f"[CLIENT STARTED] Node ID: {node_id}")

while True:
    try:
        # -------- 1. SYSTEM METRICS --------
        cpu = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent
        
        process_count = len(psutil.pids())

        # -------- 2. NETWORK METRICS --------
        net1 = psutil.net_io_counters()
        time.sleep(1)
        net2 = psutil.net_io_counters()

        upload = (net2.bytes_sent - net1.bytes_sent) / 1024
        download = (net2.bytes_recv - net1.bytes_recv) / 1024
        
        net_errors_in = net2.errin
        net_errors_out = net2.errout

        # -------- 3. TEMPERATURE --------
        temperature = 0
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                for name in temps:
                    if len(temps[name]) > 0:
                        temperature = temps[name][0].current
                        break
        except:
            temperature = 0

        # -------- 4. DATA PACKET --------
        data = {
            "node_id": node_id,
            "metrics": {
                "cpu": cpu,
                "memory": memory,
                "disk": disk,
                "process_count": process_count,
                "net_errors_in": net_errors_in,
                "net_errors_out": net_errors_out,
                "upload_kb": round(upload, 2),
                "download_kb": round(download, 2),
                "temperature": temperature
            },
            "timestamp": time.time()
        }

        # 🔐 ENCRYPT + SEND (MODIFIED)
        encrypted = cipher.encrypt(json.dumps(data).encode())
        sock.sendto(encrypted, (PROXY_HOST, PROXY_PORT))

        print(f"[{node_id}] Sent (ENCRYPTED): CPU {cpu}%")

        time.sleep(1) 

    except KeyboardInterrupt:
        break