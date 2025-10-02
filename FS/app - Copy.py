from flask import Flask, request, jsonify

app = Flask(__name__)

def fib(n):
    n = int(n)
    if n < 0:
        raise ValueError("n must be >= 0")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a+b
    return a

@app.route("/fibonacci", methods=["GET"])
def fibonacci():
    number = request.args.get("number")
    if number is None:
        return "Bad Request - missing 'number'", 400
    try:
        n = int(number)
    except:
        return "Bad Request - 'number' must be an integer", 400
    
    return jsonify({"number": n, "fibonacci": fib(n)}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9090)
