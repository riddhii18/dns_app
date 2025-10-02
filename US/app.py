from flask import Flask, request
import requests
import socket

app = Flask(__name__)

# ------------------ UDP query to AS ------------------
def query_as(hostname, as_ip, as_port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    message = f"TYPE=A\nNAME={hostname}"
    sock.sendto(message.encode(), (as_ip, int(as_port)))
    sock.settimeout(5)  # longer timeout for debugging

    try:
        data, addr = sock.recvfrom(1024)
        sock.close()

        # DEBUG: print the raw bytes received
        print("DEBUG: Raw AS response bytes:", data)

        # decode and normalize line endings
        received = data.decode(errors='ignore').replace("\r", "")
        print("DEBUG: AS response decoded:", received)

        lines = received.strip().split("\n")
        for line in lines:
            line = line.strip()
            if "VALUE=" in line:
                parts = line.split()
                for part in parts:
                    if part.startswith("VALUE="):
                        ip = part.split("=", 1)[1]
                        print("DEBUG: Parsed FS IP:", ip)
                        return ip

    except socket.timeout:
        sock.close()
        raise Exception("Timeout: Could not get IP from AS")

    raise Exception("Could not parse AS response")

# ------------------ HTTP route ------------------
@app.route("/fibonacci", methods=["GET"])
def fibonacci():
    hostname = request.args.get("hostname")
    fs_port = request.args.get("fs_port")
    number = request.args.get("number")
    as_ip = request.args.get("as_ip")
    as_port = request.args.get("as_port")

    # Validate params
    if not all([hostname, fs_port, number, as_ip, as_port]):
        return "Bad Request - Missing parameters", 400

    try:
        n = int(number)
    except:
        return "Bad Request - 'number' must be an integer", 400

    # ------------------ Query AS for FS IP ------------------
    try:
        fs_ip = query_as(hostname, as_ip, as_port)
    except Exception as e:
        return f"Could not resolve hostname {hostname}: {e}", 500

    # ------------------ Call FS ------------------
    fs_url = f"http://{fs_ip}:{fs_port}/fibonacci?number={n}"
    try:
        response = requests.get(fs_url)
        if response.status_code == 200:
            return response.text, 200
        else:
            return f"Error from FS: {response.text}", 500
    except Exception as e:
        return f"Could not reach FS: {e}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
