from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

USERS_FILE = "users.json"
CHATS_DIR = "data/chats"
DELETED_DIR = "data/deleted_chats"

os.makedirs(CHATS_DIR, exist_ok=True)
os.makedirs(DELETED_DIR, exist_ok=True)

def load_users():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w") as f:
            f.write("[]")
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    users = load_users()
    for u in users:
        if u["hidden_nick"] == data["hidden_nick"]:
            return jsonify({"status": "error", "message": "Ник уже занят"})
    data["approved"] = False
    users.append(data)
    save_users(users)
    return jsonify({"status": "ok"})

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    users = load_users()
    for u in users:
        if u["hidden_nick"] == data["hidden_nick"] and u["password"] == data["password"]:
            if not u.get("approved"):
                return jsonify({"status": "wait", "message": "Ждите одобрения"})
            return jsonify({"status": "ok"})
    return jsonify({"status": "error", "message": "Неправильный логин или пароль"})

@app.route("/send_message", methods=["POST"])
def send_message():
    data = request.json
    chat_file = os.path.join(CHATS_DIR, f"{data['chat_id']}.json")
    if os.path.exists(chat_file):
        with open(chat_file, "r") as f:
            messages = json.load(f)
    else:
        messages = []
    messages.append({"from": data["from"], "message": data["message"]})
    with open(chat_file, "w") as f:
        json.dump(messages, f)
    return jsonify({"status": "ok"})

@app.route("/get_messages", methods=["GET"])
def get_messages():
    chat_id = request.args.get("chat_id")
    chat_file = os.path.join(CHATS_DIR, f"{chat_id}.json")
    if os.path.exists(chat_file):
        with open(chat_file, "r") as f:
            messages = json.load(f)
    else:
        messages = []
    return jsonify(messages)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)