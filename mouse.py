import cv2
import time
import math
import pyautogui
import mediapipe as mp
from enum import Enum
import speech_recognition as sr
import threading
import pytesseract
import numpy as np
import os
import psutil
import warnings
warnings.filterwarnings("ignore", category=UserWarning)


# Set path to Tesseract OCR
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

class HLabel(Enum):
    MAJOR = 1
    MINOR = 0

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

class HandRecog:
    def __init__(self, label):
        self.label = label
        self.hand_result = None

    def update_hand_result(self, hand_result):
        self.hand_result = hand_result

    def get_gesture(self):
        if not self.hand_result:
            return None

        lm = self.hand_result.landmark
        fs = self.get_finger_state()

        thumb_tip = lm[4]
        thumb_mcp = lm[2]

        if fs == [0, 1, 1, 0, 0]:
            return 'v_move'
        if fs == [0, 1, 0, 0, 0]:
            return 'right_click'
        if fs == [0, 0, 1, 0, 0]:
            return 'click'
        if fs == [0, 0, 0, 0, 0] and self.dist(8, 12) < 0.04 and self.dist(4, 8) < 0.1:
            return 'double_click'

        if fs == [1, 0, 0, 0, 0] and thumb_tip.y < thumb_mcp.y:
            return 'scroll_up'
        if fs == [1, 0, 0, 0, 0] and thumb_tip.y > thumb_mcp.y:
            return 'scroll_down'

        return None

    def get_finger_state(self):
        lm = self.hand_result.landmark
        ft = [4, 8, 12, 16, 20]
        fd = [3, 6, 10, 14, 18]

        fingers = []
        for tip, dip in zip(ft, fd):
            if tip == 4:
                fingers.append(
                    lm[tip].x < lm[dip].x if self.label == HLabel.MAJOR else lm[tip].x > lm[dip].x
                )
            else:
                fingers.append(lm[tip].y < lm[dip].y)
        return fingers

    def dist(self, i, j):
        lm = self.hand_result.landmark
        return math.hypot(lm[i].x - lm[j].x, lm[i].y - lm[j].y)


class Controller:
    last_scroll = time.time()

    @staticmethod
    def handle(gesture, hand_result):
        if not gesture:
            return

        screen_x, screen_y = pyautogui.size()

        if gesture == 'v_move':
            cx, cy = hand_result.landmark[8].x, hand_result.landmark[8].y
            pyautogui.moveTo(screen_x * cx, screen_y * cy)
        elif gesture == 'click':
            pyautogui.click()
        elif gesture == 'right_click':
            pyautogui.rightClick()
        elif gesture == 'double_click':
            pyautogui.doubleClick()
        elif gesture in ['scroll_up', 'scroll_down']:
            now = time.time()
            if now - Controller.last_scroll > 1:
                scroll_amount = 100 if gesture == 'scroll_up' else -100
                pyautogui.scroll(scroll_amount)
                Controller.last_scroll = now

    @staticmethod
    def change_volume(direction):
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = interface.QueryInterface(IAudioEndpointVolume)
        current_volume = volume.GetMasterVolumeLevelScalar() * 100

        if direction == 'up' and current_volume < 100:
            volume.SetMasterVolumeLevelScalar(min(current_volume + 30, 100) / 100, None)
        elif direction == 'down' and current_volume > 0:
            volume.SetMasterVolumeLevelScalar(max(current_volume - 30, 0) / 100, None)

    @staticmethod
    def change_brightness(direction):
        import screen_brightness_control as sbc
        try:
            current = sbc.get_brightness(display=0)[0]
            if direction == 'up' and current < 100:
                sbc.set_brightness(min(current + 30, 100))
            elif direction == 'down' and current > 0:
                sbc.set_brightness(max(current - 30, 0))
        except Exception as e:
            print(f"Brightness error: {e}")

    @staticmethod
    def launch_app(app_name):
        import subprocess
        app_name = app_name.lower()
        try:
            if "youtube" in app_name:
                subprocess.Popen(["start", "https://www.youtube.com"], shell=True)
            elif "chrome" in app_name:
                subprocess.Popen(["start", "chrome"], shell=True)
            elif "duolingo" in app_name:
                subprocess.Popen(["start", "https://www.duolingo.com"], shell=True)
            elif "telegram" in app_name:
                subprocess.Popen(["start", "telegram"], shell=True)
            elif "file manager" in app_name or "files" in app_name:
                subprocess.Popen(["explorer"])
            elif "mail" in app_name or "gmail" in app_name:
                subprocess.Popen(["start", "https://mail.google.com"], shell=True)
            elif "notepad" in app_name:
                subprocess.Popen(["notepad"])
            elif "calculator" in app_name:
                subprocess.Popen(["calc"])
            else:
                print(f"App '{app_name}' not recognized.")
        except Exception as e:
            print(f"Couldn't open app: {e}")

    @staticmethod
    def close_app(app_name):
        app_name = app_name.lower()
        found = False
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                if app_name in proc.info['name'].lower():
                    os.system(f"taskkill /f /pid {proc.info['pid']}")
                    found = True
            if not found:
                print(f"Couldn't find any running app matching '{app_name}'")
        except Exception as e:
            print(f"Close app error: {e}")

    @staticmethod
    def type_text(text):
        pyautogui.write(text)

    @staticmethod
    def click_on_text(target):
        try:
            screenshot = pyautogui.screenshot()
            screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)

            d = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            for i, word in enumerate(d['text']):
                if word.strip().lower() == target.lower():
                    x, y, w, h = d['left'][i], d['top'][i], d['width'][i], d['height'][i]
                    pyautogui.click(x + w // 2, y + h // 2)
                    return
            print(f"Could not find '{target}' on screen")
        except Exception as e:
            print(f"Click on text error: {e}")


class VoiceController:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.running = True
        self.thread = threading.Thread(target=self.listen)
        self.thread.daemon = True
        self.thread.start()

    def listen(self):
        with sr.Microphone() as source:
            print("Voice control started: say 'volume up', 'type hello', etc.")
            while self.running:
                try:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                    command = self.recognizer.recognize_google(audio).lower()
                    print(f"You said: {command}")

                    if 'volume up' in command:
                        Controller.change_volume('up')
                    elif 'volume down' in command:
                        Controller.change_volume('down')
                    elif 'brightness up' in command:
                        Controller.change_brightness('up')
                    elif 'brightness down' in command:
                        Controller.change_brightness('down')
                    elif command.startswith('type'):
                        text = command[5:].strip()
                        if text:
                            Controller.type_text(text)
                        else:
                            print("Nothing to type!")
                    elif command.startswith('click on'):
                        text = command[9:].strip()
                        Controller.click_on_text(text)
                    elif 'open' in command:
                        app_name = command.replace('open', '').strip()
                        Controller.launch_app(app_name)
                    elif 'close' in command:
                        app_name = command.replace('close', '').strip()
                        Controller.close_app(app_name)

                except sr.WaitTimeoutError:
                    continue
                except sr.UnknownValueError:
                    continue
                except sr.RequestError:
                    print("Voice recognition API unavailable.")
                    break

    def stop(self):
        self.running = False


class GestureController:
    cap = cv2.VideoCapture(0)
    hr_major = None
    hr_minor = None

    @staticmethod
    def classify(results):
        GestureController.hr_major = GestureController.hr_minor = None
        for i, hand in enumerate(results.multi_handedness):
            label = hand.classification[0].label
            if label == 'Right':
                GestureController.hr_major = results.multi_hand_landmarks[i]
            else:
                GestureController.hr_minor = results.multi_hand_landmarks[i]

    def start(self):
        major = HandRecog(HLabel.MAJOR)
        minor = HandRecog(HLabel.MINOR)
        voice_control = VoiceController()

        try:
            with mp_hands.Hands(max_num_hands=2,
                                min_detection_confidence=0.1,
                                min_tracking_confidence=0.5) as hands:
                while self.cap.isOpened():
                    ret, img = self.cap.read()
                    if not ret:
                        continue

                    img = cv2.flip(img, 1)
                    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    results = hands.process(rgb)

                    if results.multi_hand_landmarks:
                        self.classify(results)

                    for recog, hr in zip([major, minor], [self.hr_major, self.hr_minor]):
                        if hr:
                            recog.update_hand_result(hr)
                            gesture = recog.get_gesture()
                            Controller.handle(gesture, hr)
                            mp_drawing.draw_landmarks(img, hr, mp_hands.HAND_CONNECTIONS)

                            if gesture:
                                cv2.putText(img, f'Gesture: {gesture}', (10, 50),
                                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                                cv2.putText(img, f'Dist 4-8: {round(recog.dist(4, 8), 2)}', (10, 80),
                                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

                    cv2.imshow("AI Virtual Mouse", img)
                    if cv2.waitKey(5) & 0xFF == 27:
                        break

        except KeyboardInterrupt:
            print("Interrupted by user.")

        finally:
            voice_control.stop()
            self.cap.release()
            cv2.destroyAllWindows()


if __name__ == "__main__":
    GestureController().start()

