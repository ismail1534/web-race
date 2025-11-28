from flask import Flask, request, jsonify, render_template
import time
import uuid
import hashlib
import os

app = Flask(__name__, template_folder='templates')

# Load flag from file
FLAG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flag.txt')
try:
    with open(FLAG_PATH) as f:
        FLAG = f.read().strip()
    print(f"[*] Flag loaded successfully from {FLAG_PATH}")
except (FileNotFoundError, IOError) as e:
    FLAG = "FLAG_NOT_FOUND"
    print(f"[!] Error loading flag.txt: {e}")
    print(f"[!] Looking for: {FLAG_PATH}")

# Global state
available_tickets = 1
purchases = {}


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/acquire', methods=['GET'])
def acquire():
    global available_tickets
    
    user = request.args.get('user')
    if not user:
        return jsonify(status="error", message="Missing user parameter"), 400
    
    # Check if tickets are available
    if available_tickets < 1:
        return jsonify(status="sold_out", message="All tickets have been sold!")
    
    # Simulate some processing time (increases race condition window)
    # This is the vulnerability: time gap between check and decrement
    hashlib.pbkdf2_hmac(
        'sha256',
        user.encode('utf-8'),
        b'galactic-shuttle',
        100_000
    )
    
    # Decrement tickets (race condition vulnerability here)
    available_tickets -= 1
    
    # Generate and store ticket
    ticket_id = uuid.uuid4().hex
    purchases.setdefault(user, []).append(ticket_id)
    
    return jsonify(
        status="ok",
        ticket=ticket_id,
        total_tickets=len(purchases.get(user, []))
    )

@app.route('/redeem', methods=['GET'])
def redeem():
    """Check user's tickets"""
    user = request.args.get('user')
    if not user:
        return jsonify(status="error", message="Missing user parameter"), 400
    
    user_tickets = purchases.get(user, [])
    return jsonify(
        status="ok",
        tickets=user_tickets,
        count=len(user_tickets)
    )

@app.route('/flag', methods=['GET'])
def flag():
    user = request.args.get('user')
    if not user:
        return jsonify(status="error", message="Missing user parameter"), 400
    
    user_ticket_count = len(purchases.get(user, []))
    
    if user_ticket_count > 4:
        return jsonify(
            status="success",
            flag=FLAG,
            message=f"Congratulations! You obtained {user_ticket_count} tickets!"
        )
    
    return jsonify(
        status="not_enough_tickets",
        got=user_ticket_count,
        message=f"You have {user_ticket_count} ticket(s). Need at least 5 to get the flag."
    )

@app.route('/status', methods=['GET'])
def status():
    """Check system status (for debugging)"""
    return jsonify(
        available_tickets=available_tickets,
        total_purchases=sum(len(tickets) for tickets in purchases.values()),
        unique_users=len(purchases)
    )

@app.route('/reset', methods=['POST'])
def reset():
    """Reset the challenge (optional, for testing)"""
    global available_tickets, purchases
    available_tickets = 1
    purchases = {}
    return jsonify(status="ok", message="Challenge reset successfully")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050, threaded=True, debug=False)