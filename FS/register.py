import requests
import socket
from flask import Flask, request, jsonify

app = Flask(__name__)

# ------------------ Fibonacci logic ------------------
def fib(n):
    n = int(n)
    if n < 0:
        raise ValueError("n must be >= 0")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

# ------------------ UDP registration ------------------
def register_to_as(hostname, ip, as_ip, as_port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    message = f"TYPE=A\nNAME={hostname} VALUE={ip} TTL=10"
    sock.sendto(message.encode(), (as_ip, int(as_port)))
    sock.close()
    print(f"Registered {hostname} → {ip} with AS at {as_ip}:{as_port}")

# ------------------ HTTP routes ------------------
@app.route("/register", methods=["PUT"])
def register():
    data = request.json
    hostname = data.get("hostname")
    ip = data.get("ip")
    as_ip = data.get("as_ip")
    as_port = data.get("as_port")

    if not all([hostname, ip, as_ip, as_port]):
        return "Bad Request - missing fields", 400

    # Register with AS
    try:
        register_to_as(hostname, ip, as_ip, as_port)
        return "Registered successfully", 201
    except Exception as e:
        return f"Failed to register: {e}", 500

@app.route("/fibonacci", methods=["GET"])
def fibonacci_route():
    number = request.args.get("number")
    if number is None:
        return "Bad Request - missing 'number'", 400
    try:
        n = int(number)
    except:
        return "Bad Request - 'number' must be integer", 400

    return jsonify({"number": n, "fibonacci": fib(n)}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9090)
