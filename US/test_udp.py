import socket
as_ip = "127.0.0.1"
as_port = 53533
req = "TYPE=A\nNAME=fibonacci.com\n".encode()
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.settimeout(2)
try:
    s.sendto(req, (as_ip, as_port))
    data, addr = s.recvfrom(4096)
    print("RESPONSE:", data.decode())
except socket.timeout:
    print("NO RESPONSE (timeout)")
except Exception as e:
    print("SOCKET ERROR:", e)
finally:
    s.close()
