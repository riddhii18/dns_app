import requests

params = {
    "hostname": "fibonacci.com",
    "fs_port": "9090",
    "number": "10",
    "as_ip": "127.0.0.1",
    "as_port": "53533"
}

resp = requests.get("http://127.0.0.1:8080/fibonacci", params=params)
print(resp.text)
