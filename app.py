import socket
import threading
import os

AS_PORT = 53533
DNS_FILE = "dns_records.txt"  # persistent storage

# Load existing records if file exists
dns_records = {}
if os.path.exists(DNS_FILE):
    with open(DNS_FILE, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 2:
                dns_records[parts[0]] = parts[1]

# Save a record to file
def save_record(name, ip):
    dns_records[name] = ip
    with open(DNS_FILE, "w") as f:
        for n, ip_addr in dns_records.items():
            f.write(f"{n} {ip_addr}\n")

def handle_message(message, addr, sock):
    message = message.decode().strip()
    lines = message.split("\n")

    if len(lines) < 2:
        print("Invalid message")
        return

    if lines[0].strip() != "TYPE=A":
        print("Unknown TYPE")
        return

    name_line = lines[1].strip()

    if "VALUE=" in name_line:
        # Registration: TYPE=A\nNAME=fibonacci.com VALUE=IP TTL=10
        parts = name_line.split()
        name = parts[0].split("=")[1]
        value = parts[1].split("=")[1]
        save_record(name, value)
        print(f"Registered {name} → {value}")
    else:
        # Query: TYPE=A\nNAME=fibonacci.com
        name = name_line.split("=")[1]
        if name in dns_records:
            value = dns_records[name]
            reply = f"TYPE=A\nNAME={name} VALUE={value} TTL=10"
            sock.sendto(reply.encode(), addr)
            print(f"Replied to query {name} → {value}")
        else:
            print(f"Query for {name} not found")

def start_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", AS_PORT))
    print(f"Authoritative Server running on UDP port {AS_PORT}")

    while True:
        message, addr = sock.recvfrom(1024)
        threading.Thread(target=handle_message, args=(message, addr, sock)).start()

if __name__ == "__main__":
    start_server()
