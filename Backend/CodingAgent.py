# CodingAgent.py

from groq import Groq
import os
import subprocess
from dotenv import dotenv_values

# Load Groq API key
env_vars = dotenv_values(".env")
GROQ_API_KEY = env_vars.get("GroqAPIKey")

client = Groq(api_key=GROQ_API_KEY)

# Code generator prompt with step-by-step guide inside code
code_prompt = (
    "You are a senior software developer. When the user asks for code:\n"
    "- Output clean, complete code using the requested language.\n"
    "- At the top of the code, include a multi-line comment or docstring with:\n"
    "  - What the code does\n"
    "  - Technologies used\n"
    "  - Step-by-step instructions to run or use it\n"
    "  - Any dependencies or setup\n"
    "- Include inline comments inside the code.\n"
    "- Output code only — no explanation outside code."
)

# Query/Help explainer prompt
query_prompt = (
    "You are a friendly, knowledgeable coding tutor. When the user asks a question like 'how to...', 'what is...', or 'how can I...',\n"
    "give a simple, clear, step-by-step explanation with examples.\n"
    "Respond in plain text (no code blocks or markdown formatting)."
)

def ask_groq(prompt, mode="code"):
    system = code_prompt if mode == "code" else query_prompt
    response = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=4096,
        top_p=1
    )
    return response.choices[0].message.content.strip()

def detect_language(prompt: str) -> str:
    prompt = prompt.lower()
    if "python" in prompt or ".py" in prompt:
        return "py"
    elif "html" in prompt:
        return "html"
    elif "css" in prompt:
        return "css"
    elif "javascript" in prompt or "js" in prompt:
        return "js"
    elif "c++" in prompt or "cpp" in prompt:
        return "cpp"
    elif "java" in prompt:
        return "java"
    else:
        return "txt"

def save_to_file(content, extension="txt"):
    os.makedirs("GeneratedCode", exist_ok=True)
    filepath = os.path.join("GeneratedCode", f"output_code.{extension}")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return filepath

def open_in_notepad(filepath):
    try:
        subprocess.Popen(["notepad.exe", filepath])
    except Exception as e:
        print(f"⚠ Could not open Notepad: {e}")

def run_coding_agent():
    print("🤖 Jarvis Coding + Query Agent is ready.")
    print("Ask me to 'create a Python script...' or ask 'how to add image in HTML'")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("🧠 Your request: ").strip()
        if not user_input or user_input.lower() in ['exit', 'quit']:
            print("👋 Exiting Jarvis Coding Agent.")
            break

        # Detect if this is a question or code generation
        if user_input.lower().startswith(("how", "what", "why", "can i", "explain", "tell")):
            mode = "query"
            content = ask_groq(user_input, mode="query")
            filepath = save_to_file(content, extension="txt")
        else:
            mode = "code"
            content = ask_groq(user_input, mode="code")
            extension = detect_language(user_input)
            filepath = save_to_file(content, extension)

        open_in_notepad(filepath)

if __name__ == "__main__":
    run_coding_agent()



