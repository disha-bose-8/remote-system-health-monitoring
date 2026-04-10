# Remote System Health Monitoring Service

A UDP socket-based distributed monitoring system that collects real-time system health metrics from multiple remote nodes, aggregates them at a central server, triggers threshold-based alerts, and visualises live status via a web dashboard.

---

##  Problem Statement

Modern distributed systems require continuous monitoring of multiple machines. Manual inspection is inefficient and does not scale. This project provides a lightweight, real-time monitoring solution using low-level socket programming with secure communication and alerting.

---

##  Objectives

* Use raw UDP sockets for all communication
* Support multiple concurrent monitoring nodes
* Secure all transmitted data using encryption (Fernet)
* Aggregate and store real-time and historical metrics
* Trigger alerts on threshold violations
* Provide a live dashboard for monitoring system health
* Evaluate system performance under load

---

##  System Architecture

```
[Client Node 1] ─┐
[Client Node 2] ──┼──► [UDP Proxy :7777] ──► [Aggregation Server :8888]
[Client Node N] ─┘                                    │
                                               [Query Server :8889]
                                                      │
                                              [Web Dashboard :5000]
```

---

##  Communication Flow

```
Client → Encrypt → Proxy(7777) → Forward → Server(8888)
Server → Query Server(8889) → Dashboard(5000) → UI
```

---

##  Protocol Design

* Transport: **UDP (SOCK_DGRAM)**
* Format: **Fernet-encrypted JSON**

Example packet:

```json
{
  "node_id": "node1",
  "metrics": { "cpu": 42.0, "memory": 61.0, "disk": 54.0 },
  "timestamp": 1718000000.0
}
```

### Query Commands

| Command                               | Description              |
| ------------------------------------- | ------------------------ |
| `{"cmd": "status"}`                   | Returns all node metrics |
| `{"cmd": "alerts"}`                   | Returns recent alerts    |
| `{"cmd": "history", "node": "node1"}` | Returns node history     |

---

##  Components

| Component    | File               | Port | Role                        |
| ------------ | ------------------ | ---- | --------------------------- |
| Client       | `client1.py`       | —    | Collects & encrypts metrics |
| Proxy        | `proxy1.py`        | 7777 | UDP relay                   |
| Server       | `server1.py`       | 8888 | Aggregation + alerts        |
| Query Server | `server1.py`       | 8889 | Handles dashboard queries   |
| Dashboard    | `webdashboard1.py` | 5000 | Flask UI                    |
| Load Test    | `load_test.py`     | —    | Performance evaluation      |

---

##  Features

* Multi-node monitoring using unique `node_id`
* Real-time metrics (CPU, memory, disk, network, temperature, processes)
* Lightweight UDP communication
* End-to-end encryption using Fernet
* Threshold-based alerting system
* Auto-refresh dashboard with live status
* Stale node detection (>15 seconds)
* Performance testing with concurrent nodes

---

##  Security

* Encryption: **Fernet (AES-128-CBC + HMAC-SHA256)**

Ensures:

* Confidentiality
* Integrity
* Replay protection

 Notes:

* SSL/TLS is not directly applicable to UDP (DTLS required)
* Fernet is used as payload-level security for this project

---

##  Requirements

```bash
pip install psutil flask cryptography
```

Python 3.8+

---

## ▶ How to Run

### Step 1: Start Server

```bash
python server1.py
```

### Step 2: Start Proxy

```bash
python proxy1.py
```

### Step 3: Start Clients

```bash
python client1.py node1
python client1.py node2
```

### Step 4: Start Dashboard

```bash
python webdashboard1.py
```

Open:

```
http://localhost:5000
```

---

##  Performance Evaluation

Run:

```bash
python load_test.py
```

Measures:

* Throughput (packets/sec)
* Send latency (ms)
* Dashboard query RTT (ms)

Tested with:

* 1, 5, 10, 20 concurrent nodes

---

##  Observations

* UDP provides very low latency (<1 ms)
* System scales linearly up to 20 nodes
* Dashboard response remains <3 ms
* Bottleneck: single-threaded receive loop at high scale

---

##  Error Handling & Optimizations

* Invalid packets safely ignored
* JSON parsing failures handled
* Timeout handling in dashboard queries
* Memory bounded using `deque(maxlen=100)`
* Stale node detection implemented

---

##  Repository Structure

```
remote-health-monitor/
├── client1.py
├── server1.py
├── proxy1.py
├── webdashboard1.py
├── load_test.py
├── README.md
```

---

##  Limitations

* UDP does not guarantee delivery
* Single-threaded server may limit scalability
* Hardcoded encryption key (for demonstration only)

---

##  Future Improvements

* Add DTLS for secure UDP transport
* Introduce multithreading/async for scalability
* Use environment-based key management
* Add database storage for persistence
* Deploy across distributed infrastructure

---

Jackfruit Mini Project – Socket Programming
