**AI Virtual Mouse Along with Voice Assistant**

This project is an **AI-powered virtual mouse and smart voice assistant** that allows you to control your computer using:

✔ **Hand gestures**
✔ **Voice commands**
✔ **OCR-based text clicking**

It combines **MediaPipe**, **OpenCV**, **PyAutoGUI**, **SpeechRecognition**, **Tesseract OCR**, and more to create a complete hands-free interaction system.

---
**Features**

### **🖐️ 1. Hand Gesture Control**

Control your mouse using your hands in front of the camera.

| Gesture                                  | Action           |
| ---------------------------------------- | ---------------- |
| ✌️ Index + Middle fingers up             | **Move cursor**  |
| ☝️ Only index finger up                  | **Right click**  |
| 🖕 Only middle finger up                 | **Left click**   |
| 🤏 Thumb + Index + Middle close together | **Double click** |
| 👍 Thumb pointing up                     | **Scroll Up**    |
| 👎 Thumb pointing down                   | **Scroll Down**  |

Works with both **right and left hands** (major/minor hand detection).

---

### **🎤 2. Voice Command Control**

Speak commands anytime — voice recognition runs in a background thread.

#### Examples:

| Command                           | Action                   |
| --------------------------------- | ------------------------ |
| “volume up”                       | Increase volume          |
| “volume down”                     | Decrease volume          |
| “brightness up”                   | Increase brightness      |
| “brightness down”                 | Decrease brightness      |
| “type hello world”                | Types any text           |
| “click on submit”                 | Clicks on text using OCR |
| “open chrome / youtube / notepad” | Opens application        |
| “close chrome / notepad”          | Closes running apps      |

---

### **🔍 3. OCR-Based Screen Text Clicking**

The system can:

1. Take a screenshot
2. Read all visible text
3. Find the exact word
4. Move the cursor and click on it

Useful for clicking UI buttons by saying:
➡ “**click on login**”
➡ “**click on continue**”

---

## 🛠️ **Technologies Used**

* **Python**
* **OpenCV** – camera input & image processing
* **MediaPipe** – hand tracking
* **PyAutoGUI** – mouse & keyboard automation
* **SpeechRecognition** – voice commands
* **Tesseract OCR** – read screen text
* **PyCAW** – system volume control
* **screen_brightness_control** – brightness
* **psutil** – manage active apps
* **Threading** – background voice listener

---

## 📦 **Installation**

### **1. Install Required Python Packages**

```bash
pip install opencv-python mediapipe pyautogui speechrecognition numpy pytesseract psutil comtypes pycaw screen_brightness_control
```

### **2. Install Tesseract OCR**

Download from (Windows installer):
[https://github.com/tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract)

After installing, update path in code:

```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### **3. Install PyAudio**

If normal install fails:

```bash
pip install pipwin
pipwin install pyaudio
```

---

## ▶️ **How to Run**

Run the main file:

```bash
python main.py
```

* Webcam opens automatically
* Use gestures to control mouse
* Use voice commands anytime
* Press **ESC** to exit program

---

## 📁 **Project Structure**

```
AI-Virtual-Mouse/
│
├── main.py                # Main script
├── README.md              # Documentation
└── requirements.txt       # Dependencies list
```

---

## 🧠 **How the System Works**

### **1. Gesture Detection**

* Webcam captures frames
* MediaPipe detects hand landmarks
* Finger states are analyzed
* Gestures are mapped to actions like move, click, scroll

### **2. Voice Recognition**

* Always running in a background thread
* Converts speech → text
* Identifies keywords (open, close, type, volume, etc.)
* Executes commands immediately

### **3. OCR Text Clicking**

* Takes a real-time screenshot
* Reads screen text using Tesseract
* Finds target word position
* Moves mouse and clicks on it

---

## 🛑 **Known Limitations**

* Works best in **good lighting**
* Very fast hand movements may not track perfectly
* Voice recognition depends on microphone clarity
* OCR works best with clear, readable UI text

---

## 🌟 **Future Improvements**

* Add custom voice command configuration
* Gesture calibration for different hand sizes
* Multi-hand gesture combinations
* UI overlay showing detected gestures in real-time

---

