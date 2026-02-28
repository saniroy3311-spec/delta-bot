from flask import Flask, request
import requests
import hmac, hashlib, time, os

app = Flask(__name__)

DELTA_API_KEY = os.environ.get("DELTA_API_KEY")
DELTA_API_SECRET = os.environ.get("DELTA_API_SECRET")
BASE_URL = "https://api.delta.exchange"

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    
    side = data['side'].lower()
    price = float(data['price'])
    qty = float(data['qty'])

    order = {
        "product_id": 84,
        "size": qty,
        "side": side,
        "order_type": "limit",
        "limit_price": price
    }

    ts = str(int(time.time() * 1000))
    payload = str(order)
    message = ts + "POST" + "/orders" + payload

    signature = hmac.new(
        DELTA_API_SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

    headers = {
        "api-key": DELTA_API_KEY,
        "timestamp": ts,
        "signature": signature,
        "Content-Type": "application/json"
    }

    response = requests.post(BASE_URL + "/orders", json=order, headers=headers)
    return {"response": response.text}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
