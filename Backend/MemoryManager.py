import os
import json
from datetime import datetime

# File paths
base_path = os.path.join(os.path.dirname(__file__), "../Data")
manager_path = os.path.join(base_path, "Manager.json")

# Ensure Data folder exists
os.makedirs(base_path, exist_ok=True)

# ---------------------- JSON Utility Functions ----------------------
def load_json(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}

def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

# ---------------------- Initialization ----------------------
def init_manager_json():
    if not os.path.exists(manager_path):  # ✅ Only create once
        data = {
            "task_memory": {},
            "reminder_memory": [],
            "user_preferences": {
                "likes": [],
                "dislikes": [],
                "name": None,
                "mood": None
            }
        }
        save_json(manager_path, data)

# ---------------------- Memory Update Functions ----------------------
def update_manager_memory(key, value):
    data = load_json(manager_path)

    if key == "like":
        if value not in data["user_preferences"]["likes"]:
            data["user_preferences"]["likes"].append(value)

    elif key == "dislike":
        if value not in data["user_preferences"]["dislikes"]:
            data["user_preferences"]["dislikes"].append(value)

    elif key == "name":
        data["user_preferences"]["name"] = value

    elif key == "mood":
        data["user_preferences"]["mood"] = value

    elif key == "reminder":
        reminder = {"text": value, "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        data["reminder_memory"].append(reminder)

    elif key == "task":
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data["task_memory"][timestamp] = value

    save_json(manager_path, data)

# ---------------------- User Input Parser ----------------------
def handle_user_input(text):
    text = text.lower()
    if "i like" in text:
        item = text.split("i like")[-1].strip()
        update_manager_memory("like", item)
        return f"Got it! You like {item}."

    elif "i dislike" in text:
        item = text.split("i dislike")[-1].strip()
        update_manager_memory("dislike", item)
        return f"Understood! You dislike {item}."

    elif "my name is" in text:
        name = text.split("my name is")[-1].strip().capitalize()
        update_manager_memory("name", name)
        return f"Nice to meet you, {name}."

    elif "i feel" in text:
        mood = text.split("i feel")[-1].strip()
        update_manager_memory("mood", mood)
        return f"Noted your mood as {mood}."

    elif "remind me to" in text:
        task = text.split("remind me to")[-1].strip()
        update_manager_memory("reminder", task)
        return f"Reminder set: {task}"

    elif "i need to" in text:
        task = text.split("i need to")[-1].strip()
        update_manager_memory("task", task)
        return f"Task noted: {task}"

    return "I'm not sure what to do with that info yet."

# ---------------------- Main ----------------------
if __name__ == "__main__":
    print("=== Jarvis MemoryManager ===")
    init_manager_json()
    while True:
        user_input = input("🧠 Say something to Jarvis (or type 'exit'): ")
        if user_input.lower() in ["exit", "quit"]:
            print("👋 Exiting MemoryManager.")
            break
        print("✅", handle_user_input(user_input))
