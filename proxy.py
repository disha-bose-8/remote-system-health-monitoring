import socket

PROXY_HOST = "0.0.0.0"
PROXY_PORT = 7777

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8888

proxy = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
proxy.bind((PROXY_HOST, PROXY_PORT))

print(f"[PROXY] Listening on {PROXY_PORT}...")

while True:
    data, client_addr = proxy.recvfrom(4096)

    print(f"[PROXY] Received from {client_addr}")

    # Forward to aggregation server
    proxy.sendto(data, (SERVER_HOST, SERVER_PORT))