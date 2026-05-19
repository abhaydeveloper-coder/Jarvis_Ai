import os
import re
import subprocess
import platform
import asyncio
import webbrowser
import keyboard
import requests
import pyautogui
import time
import pygetwindow as gw
from bs4 import BeautifulSoup
from AppOpener import open as appopen
from pywhatkit import playonyt, search
from rich import print
from dotenv import dotenv_values
from groq import Groq
from TextToSpeech import TextToSpeech

# Load environment variables
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")
client = Groq(api_key=GroqAPIKey)

useragent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36"
messages = []

def acknowledge(message: str):
    TextToSpeech(message)  # This uses your existing TTS function
    print(f"[green]Jarvis: {message}[/green]")  # Optional print to console

# --- App Handling ---
def OpenApp(app):
    try:
        acknowledge(f"Opening {app}")
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        acknowledge(f"{app} not found. Searching on Google.")
        print(f"[yellow]App '{app}' not found. Trying Google fallback...[/yellow]")
        try:
            url = f"https://www.google.com/search?q={app}"
            print(f"[green]Opening: {url}[/green]")
            webbrowser.open(url)
            return True
        except Exception as e:
            acknowledge("Failed to open or search the app.")
            return False

def CloseApp(app):
    try:
        from AppOpener import close as appclose
        acknowledge(f"Closing {app}")
        appclose(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        acknowledge(f"Could not close {app}")
        return False

# --- YouTube ---
def PlayYoutube(query):
    acknowledge(f"Playing {query} on YouTube")
    playonyt(query)
    return True

# --- Google Search ---
def GoogleSearch(query):
    acknowledge(f"Searching Google for {query}")
    webbrowser.open(f"https://www.google.com/search?q={query}")
    return True

# --- System Controls ---
def System(command):
    key_map = {
        "mute": "volume mute",
        "unmute": "volume mute",
        "volume up": "volume up",
        "volume down": "volume down"
    }
    action = key_map.get(command.lower())
    if action:
        acknowledge(f"Performing system command: {command}")
        keyboard.press_and_release(action)
        return True
    acknowledge(f"Unknown system command: {command}")
    return False

# --- AI Content Writer ---
def AIContentWriter(prompt: str):
    messages.clear()
    messages.append({"role": "user", "content": f"Write a {prompt}"})
    try:
        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=False
        )
        answer = response.choices[0].message.content.strip()
        clean_answer = "\n".join([line.strip() for line in answer.splitlines() if line.strip()])
        return clean_answer
    except Exception as e:
        return f"Error generating content: {e}"

def Content(topic):
    acknowledge(f"Creating content about {topic}")
    filename = rf"Data\{topic.lower().replace(' ', '_')}.txt"
    os.makedirs("Data", exist_ok=True)
    content = AIContentWriter(topic)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    subprocess.Popen(['notepad.exe', filename])
    return True

# --- WhatsApp Messaging ---
def open_whatsapp():
    try:
        subprocess.Popen(
            ["start", "shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App"],
            shell=True
        )
        time.sleep(6)
        return True
    except Exception as e:
        print(f"[-] Failed to open WhatsApp: {e}")
        return False

def focus_whatsapp():
    for _ in range(5):
        windows = gw.getWindowsWithTitle("WhatsApp")
        if windows:
            win = windows[0]
            win.minimize()
            time.sleep(1)
            win.maximize()
            win.activate()
            time.sleep(2)
            return True
        time.sleep(1)
    print("[-] WhatsApp window not found.")
    return False

def send_whatsapp_message(contact_name, message):
    try:
        if not focus_whatsapp():
            return False

        # Step 1: Search the contact
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(1)
        pyautogui.write(contact_name, interval=0.1)
        time.sleep(3)  # Wait for search results to load

        # Step 2: Select the contact using Tab and Enter
        keyboard.press_and_release('tab')
        time.sleep(1.5)  # Increased to ensure selection works
        keyboard.press_and_release('enter')
        time.sleep(2)  # Wait for chat to load

        # Step 3: Type and send the message
        pyautogui.write(message, interval=0.05)
        time.sleep(0.5)
        keyboard.press_and_release('enter')

        return True
    except Exception as e:
        print(f"[-] Message failed: {e}")
        return False

async def HandleWhatsapp(command):
    try:
        command = command.lower().strip()

        if "send message to" not in command:
            print("[!] Invalid command. Use: send message to <contact> <message>")
            return False

        # Extract the portion after "send message to"
        rest = command.split("send message to", 1)[-1].strip()
        words = rest.split()

        if len(words) < 2:
            print("[!] Not enough words to extract name and message.")
            return False

        # Only use the first word as contact name
        name = words[0]
        msg = " ".join(words[1:]).strip()

        if not msg:
            msg = "Hi"

        print(f"[✓] Contact: {name}")
        print(f"[✓] Message: {msg}")

        open_whatsapp()
        await asyncio.sleep(6)
        return send_whatsapp_message(name, msg)

    except Exception as e:
        print(f"[!] Error in HandleWhatsapp: {e}")
        return False

# For System shutdown,lock,restart
def lock_system():
    os.system("rundll32.exe user32.dll,LockWorkStation")

def logout_system():
    os.system("shutdown /l")

def shutdown_system():
    os.system("shutdown /s /t 1")

def restart_system():
    os.system("shutdown /r /t 1")

import ctypes

def handle_system_commands(command: str):
    cmd = command.strip().lower()
    if cmd == "lock system":
        ctypes.windll.user32.LockWorkStation()
    elif cmd in ["shutdown", "restart", "logout"]:
        confirm = input(f"Are you sure you want to {cmd}? (yes/no): ").lower()
        if confirm == "yes":
            if cmd == "shutdown":
                os.system("shutdown /s /t 1")
            elif cmd == "restart":
                os.system("shutdown /r /t 1")
            elif cmd == "logout":
                os.system("shutdown /l")
        else:
            print("[✓] Cancelled.")

# --- Command Processor ---
async def TranslateAndExecute(commands: list[str]):
    tasks = []
    for command in commands:
        command = command.strip().lower()
        if not command:
            continue
        if command.startswith("open "):
            tasks.append(asyncio.to_thread(OpenApp, command.removeprefix("open ")))
        elif command.startswith("close "):
            tasks.append(asyncio.to_thread(CloseApp, command.removeprefix("close ")))
        elif command.startswith("system "):
            tasks.append(asyncio.to_thread(System, command.removeprefix("system ")))
        elif command.startswith("play "):
            tasks.append(asyncio.to_thread(PlayYoutube, command.removeprefix("play ")))
        elif command.startswith("google search "):
            tasks.append(asyncio.to_thread(GoogleSearch, command.removeprefix("google search ")))
        elif command.startswith("write ") or command.startswith("make ") or command.startswith("create "):
            task_topic = command.removeprefix("write ").removeprefix("make ").removeprefix("create ")
            tasks.append(asyncio.to_thread(Content, task_topic.strip()))
        elif command.startswith("send message to"):
            tasks.append(HandleWhatsapp(command))
        elif command.startswith("write ") or command.startswith("make ") or command.startswith("create ") or command.startswith("content "):
            task_topic = command.removeprefix("write ").removeprefix("make ").removeprefix("create ").removeprefix("content ")
            tasks.append(asyncio.to_thread(Content, task_topic.strip()))
        elif command.startswith("system "):
            tasks.append(asyncio.to_thread(System, command.removeprefix("system ")))     
        else:
            print(f"[red]Unknown command: {command}[/red]") 
    results = await asyncio.gather(*tasks)
    for result in results:
        yield result

# --- Main Automation ---
async def Automation(commands: list[str]):
    async for _ in TranslateAndExecute(commands):
        pass
    return True

# --- Entry Point ---
if __name__ == "__main__":
    raw = input("Enter your command: ").lower()
    split_commands = [cmd.strip() for part in raw.split(" and ") for cmd in part.split(",") if cmd.strip()]
    asyncio.run(Automation(split_commands))
