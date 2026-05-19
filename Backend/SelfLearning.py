# Backend/SelfLearning.py

import os
import json
from datetime import datetime
from groq import Groq
from dotenv import dotenv_values

# === Load Groq API Key ===
env = dotenv_values(".env")
groq_api = Groq(api_key=env["GroqAPIKey"])

# === Setup save path ===
KNOWLEDGE_DIR = "Backend/Knowledge"
os.makedirs(KNOWLEDGE_DIR, exist_ok=True)

# === Prompt LLaMA to learn deeply ===
def ask_llama_to_learn(topic):
    prompt = f"""
You are Jarvis, an intelligent AI assistant.

Your task is to learn and explain everything about: "{topic}".

Organize the knowledge into a clean JSON format like this:

{{
  "introduction": "...",
  "types": "...",
  "applications": "...",
  "benefits": "...",
  "challenges": "..."
}}

Write ONLY valid JSON. No markdown, no extra comments.
"""


    print("[🧠] Asking LLaMA to learn deeply...")
    chat = groq_api.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )

    reply = chat.choices[0].message.content

    try:
        return json.loads(reply)
    except json.JSONDecodeError:
        print("[⚠️] Failed to parse JSON. Returning raw fallback.")
        return {"raw_summary": reply}

# === Save topic ===
def save_topic(topic, chunks):
    path = os.path.join(KNOWLEDGE_DIR, f"{topic.lower().replace(' ', '_')}.json")
    json.dump({
        "topic": topic,
        "chunks": chunks,
        "last_updated": str(datetime.now())
    }, open(path, "w", encoding="utf-8"), indent=4)
    print(f"[✅] Saved to: {path}")

# === Load topic ===
def load_topic(topic):
    path = os.path.join(KNOWLEDGE_DIR, f"{topic.lower().replace(' ', '_')}.json")
    return json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else None

# === Learn a topic ===
def learn_topic(topic):
    chunks = ask_llama_to_learn(topic)
    save_topic(topic, chunks)
    return f"I have learned about {topic} and saved it."

# === Get a part ===
def get_topic_part(topic, part):
    data = load_topic(topic)
    if not data:
        return f"I haven't learned about {topic} yet."
    chunks = data["chunks"]
    if part.lower() in chunks:
        return chunks[part.lower()]
    elif "raw_summary" in chunks:
        return f"[Raw Fallback]:\n{chunks['raw_summary']}"
    return f"No {part} found."

# === CLI Test Mode ===
if __name__ == "__main__":
    print("📘 Jarvis One-Source Learning Mode")
    topic = input("📣 What should I learn about? ").strip()
    result = learn_topic(topic)
    print("\n[Jarvis]:", result)

    while True:
        part = input("\n📌 Which part do you want to see? (introduction / types / applications / exit): ").strip().lower()
        if part == "exit":
            break
        print(f"\n[{part.upper()}]:\n")
        print(get_topic_part(topic, part))
