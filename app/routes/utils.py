import json
import os

HISTORY_DIR = "app/history"
os.makedirs(HISTORY_DIR, exist_ok=True)

def get_user_file(username: str):
    return os.path.join(HISTORY_DIR, f"{username}_history.json")

def save_conversation_json(username: str, question: str, context: str, recommendations: str):
    user_file = get_user_file(username)
    if os.path.exists(user_file):
        with open(user_file, "r") as f:
            history = json.load(f)
    else:
        history = []

    history.append({
        "question": question,
        "context": context,
        "recommendations": recommendations
    })

    with open(user_file, "w") as f:
        json.dump(history, f, indent=4)

def load_conversations(username: str):
    user_file = get_user_file(username)
    if os.path.exists(user_file):
        with open(user_file, "r") as f:
            return json.load(f)
    return []
