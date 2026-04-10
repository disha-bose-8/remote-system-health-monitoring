"""
load_test.py – Performance evaluation for Remote System Health Monitoring
Simulates N concurrent nodes sending metrics to the proxy and measures latency, throughput.
"""

import socket
import json
import time
import threading
import statistics
from cryptography.fernet import Fernet

key = b'jhDE4dF3pk0TRdJGoCuHJzuuNoJl4C06rLZ39QCK13g='
cipher = Fernet(key)

PROXY_HOST = "127.0.0.1"
PROXY_PORT = 7777
QUERY_HOST = "127.0.0.1"
QUERY_PORT = 8889

METRICS_PAYLOAD = {
    "cpu": 45.0, "memory": 62.0, "disk": 55.0,
    "process_count": 120, "net_errors_in": 0, "net_errors_out": 0,
    "upload_kb": 12.5, "download_kb": 30.0, "temperature": 52.0
}

results = {"latencies": [], "lock": threading.Lock()}


def simulated_node(node_id: str, num_packets: int):
    """Simulate a single node sending metrics and record send latency."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(3)
    local_latencies = []

    for _ in range(num_packets):
        payload = {
            "node_id": node_id,
            "metrics": METRICS_PAYLOAD,
            "timestamp": time.time()
        }
        encrypted = cipher.encrypt(json.dumps(payload).encode())

        t0 = time.perf_counter()
        sock.sendto(encrypted, (PROXY_HOST, PROXY_PORT))
        t1 = time.perf_counter()

        local_latencies.append((t1 - t0) * 1000)  # ms
        time.sleep(0.05)  # 20 packets/sec per node

    sock.close()
    with results["lock"]:
        results["latencies"].extend(local_latencies)


def query_status_latency(num_queries: int = 20):
    """Measure dashboard query latency."""
    latencies = []
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(2)

    for _ in range(num_queries):
        t0 = time.perf_counter()
        try:
            s.sendto(json.dumps({"cmd": "status"}).encode(), (QUERY_HOST, QUERY_PORT))
            s.recvfrom(65535)
            t1 = time.perf_counter()
            latencies.append((t1 - t0) * 1000)
        except socket.timeout:
            pass

    s.close()
    return latencies


def run_load_test(num_nodes: int, packets_per_node: int = 50):
    print(f"\n{'='*60}")
    print(f" LOAD TEST: {num_nodes} concurrent nodes × {packets_per_node} packets")
    print(f"{'='*60}")

    results["latencies"] = []

    threads = []
    t_start = time.perf_counter()

    for i in range(num_nodes):
        t = threading.Thread(
            target=simulated_node,
            args=(f"node_{i}", packets_per_node)
        )
        threads.append(t)

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    t_end = time.perf_counter()

    total_packets = num_nodes * packets_per_node
    elapsed = t_end - t_start
    throughput = total_packets / elapsed

    lats = results["latencies"]

    if lats:
        print(f"  Total packets sent   : {total_packets}")
        print(f"  Total time           : {elapsed:.2f}s")
        print(f"  Throughput           : {throughput:.1f} pkt/s")
        print(f"  Send latency (ms)")
        print(f"    Min   : {min(lats):.3f}")
        print(f"    Max   : {max(lats):.3f}")
        print(f"    Mean  : {statistics.mean(lats):.3f}")
        print(f"    Median: {statistics.median(lats):.3f}")
        print(f"    Stdev : {statistics.stdev(lats):.3f}" if len(lats) > 1 else "")

    # Query latency
    q_lats = query_status_latency(20)
    if q_lats:
        print(f"  Dashboard query RTT (ms)")
        print(f"    Mean  : {statistics.mean(q_lats):.2f}")
        print(f"    Max   : {max(q_lats):.2f}")

    return {
        "nodes": num_nodes,
        "throughput": round(throughput, 1),
        "mean_latency_ms": round(statistics.mean(lats), 3) if lats else 0,
        "max_latency_ms": round(max(lats), 3) if lats else 0,
        "query_mean_ms": round(statistics.mean(q_lats), 2) if q_lats else 0,
    }


if __name__ == "__main__":
    print("Remote Health Monitor – Load Test")
    print("Ensure server1.py and proxy1.py are running first.\n")

    all_results = []

    for n in [1, 5, 10, 20]:
        r = run_load_test(num_nodes=n, packets_per_node=30)
        all_results.append(r)
        time.sleep(1)

    print("\n\n=== SUMMARY TABLE ===")
    print(f"{'Nodes':>6} | {'Throughput (pkt/s)':>20} | {'Mean Send (ms)':>16} | {'Max Send (ms)':>14} | {'Query RTT (ms)':>15}")
    print("-" * 80)

    for r in all_results:
        print(f"{r['nodes']:>6} | {r['throughput']:>20.1f} | {r['mean_latency_ms']:>16.3f} | {r['max_latency_ms']:>14.3f} | {r['query_mean_ms']:>15.2f}")