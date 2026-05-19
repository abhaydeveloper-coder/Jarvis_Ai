# Backend/ScreenReader.py

import pytesseract
import pyautogui
import cv2
import numpy as np
import sys
import os

# ✅ Add project root to sys.path so we can import cleanly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# ✅ Import your TTS function
from Backend.TextToSpeech import TextToSpeech

# ✅ Set path to tesseract executable
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# 📸 Screenshot (full or region)
def capture_screen(region=None):
    if region:
        x1, y1, x2, y2 = region
        x, y, w, h = x1, y1, x2 - x1, y2 - y1
        screenshot = pyautogui.screenshot(region=(x, y, w, h))
    else:
        screenshot = pyautogui.screenshot()
    frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    return frame

# 🧠 OCR from image
def extract_text(frame):
    return pytesseract.image_to_string(frame).strip()

# 🖱️ Drag and select region
def select_region_with_mouse():
    print("📍 Drag and release your mouse to select an area.")
    try:
        import tkinter as tk

        root = tk.Tk()
        root.attributes("-fullscreen", True)
        root.attributes("-alpha", 0.3)
        root.configure(bg='black')
        start_x = start_y = end_x = end_y = 0
        rect = None

        def on_click(event):
            nonlocal start_x, start_y
            start_x, start_y = event.x, event.y

        def on_drag(event):
            nonlocal rect
            canvas.delete(rect)
            rect = canvas.create_rectangle(start_x, start_y, event.x, event.y, outline='red', width=2)

        def on_release(event):
            nonlocal end_x, end_y
            end_x, end_y = event.x, event.y
            root.quit()

        canvas = tk.Canvas(root, bg='black')
        canvas.pack(fill="both", expand=True)
        canvas.bind("<Button-1>", on_click)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)

        root.mainloop()
        root.destroy()
        return (min(start_x, end_x), min(start_y, end_y), max(start_x, end_x), max(start_y, end_y))
    except Exception as e:
        TextToSpeech("Mouse selection failed. Please install tkinter.")
        print(f"Error: {e}")
        return None

# 📖 Read full screen
# 📖 Read full screen
def read_full_screen():
    TextToSpeech("Sir, you're now reading the entire screen.")
    frame = capture_screen()
    text = extract_text(frame)
    TextToSpeech(text if text else "Sorry sir, no readable text was found on the screen.")

# 📖 Read selected region
def read_selected_region():
    TextToSpeech("Sir, please use your mouse to select the area you'd like me to read.")
    region = select_region_with_mouse()
    if region:
        TextToSpeech("Sir, you're now reading the selected portion of the screen.")
        frame = capture_screen(region)
        text = extract_text(frame)
        TextToSpeech(text if text else "Sorry sir, I couldn’t find any text in that region.")
    else:
        TextToSpeech("No region was selected, sir.")

# 🧪 Test mode
def run_screen_reader():
    print("\n🧠 Jarvis Screen Reader")
    print("1. Read full screen")
    print("2. Read selected region")
    choice = input("Choose (1 or 2): ").strip()

    if choice == "1":
        read_full_screen()
    elif choice == "2":
        read_selected_region()
    else:
        TextToSpeech("Invalid choice.")

# Run for testing
if __name__ == "__main__":
    run_screen_reader()

