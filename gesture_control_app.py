"""
HAND GESTURE BASED INTERACTION SYSTEM
------------------------------------
Features:
- Login system
- Virtual Mouse
- Scroll control
- Volume control
- Brightness control

Login Credentials:
Username: admin
Password: admin123

HOW TO RUN (AFTER CLONING FROM GITHUB):
1. pip install -r requirements.txt
2. python gesture_control_app.py
3. Open browser: http://127.0.0.1:5000

NOTE:
This project requires webcam and system-level access,
so it MUST be run locally (GitHub does not execute it).
"""

from flask import Flask, request, redirect, url_for
import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import screen_brightness_control as sbc
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL

app = Flask(__name__)

# ---------------- LOGIN DETAILS ----------------
USERNAME = "admin"
PASSWORD = "admin123"

# ---------------- FRONTEND (INLINE HTML + CSS) ----------------
LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Login</title>
<style>
body{font-family:Arial;background:linear-gradient(120deg,#2b5876,#4e4376);color:white;text-align:center}
.box{width:350px;margin:150px auto;padding:30px;background:rgba(0,0,0,0.4);border-radius:10px}
input,button{width:90%;padding:10px;margin:10px}
button{background:#00c6ff;border:none;font-weight:bold;cursor:pointer}
</style>
</head>
<body>
<div class="box">
<h2>Gesture Control Login</h2>
<form method="POST">
<input type="text" name="username" placeholder="Username" required>
<input type="password" name="password" placeholder="Password" required>
<button type="submit">Login</button>
</form>
</div>
</body>
</html>
"""

DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Dashboard</title>
<style>
body{font-family:Arial;background:#1f1f1f;color:white;text-align:center}
.box{width:400px;margin:150px auto;padding:30px;background:#2c2c2c;border-radius:10px}
button{padding:12px 30px;background:#00ffcc;border:none;font-weight:bold;cursor:pointer}
</style>
</head>
<body>
<div class="box">
<h1>Hand Gesture Control System</h1>
<p>
✔ Virtual Mouse<br>
✔ Scroll Control<br>
✔ Volume Control<br>
✔ Brightness Control
</p>
<a href="/start"><button>START SYSTEM</button></a>
</div>
</body>
</html>
"""

# ---------------- ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USERNAME and request.form["password"] == PASSWORD:
            return redirect(url_for("dashboard"))
    return LOGIN_HTML

@app.route("/dashboard")
def dashboard():
    return DASHBOARD_HTML

@app.route("/start")
def start():
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()
    draw = mp.solutions.drawing_utils

    cap = cv2.VideoCapture(0)

    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))

    while True:
        success, img = cap.read()
        img = cv2.flip(img, 1)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        if result.multi_hand_landmarks:
            for hand in result.multi_hand_landmarks:
                lm = []
                h, w, _ = img.shape
                for point in hand.landmark:
                    lm.append((int(point.x * w), int(point.y * h)))

                # Mouse movement
                pyautogui.moveTo(lm[8][0] * 2, lm[8][1] * 2)

                # Scroll
                if lm[12][1] < lm[8][1]:
                    pyautogui.scroll(40)
                else:
                    pyautogui.scroll(-40)

                # Volume control
                distance = np.linalg.norm(np.array(lm[4]) - np.array(lm[8]))
                vol = np.interp(distance, [30, 200], [-65, 0])
                volume.SetMasterVolumeLevel(vol, None)

                # Brightness control
                brightness = np.interp(distance, [30, 200], [10, 100])
                sbc.set_brightness(int(brightness))

                draw.draw_landmarks(img, hand, mp_hands.HAND_CONNECTIONS)

        cv2.imshow("Hand Gesture Control", img)
        if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
            break

    cap.release()
    cv2.destroyAllWindows()
    return "System stopped"

if __name__ == "__main__":
    app.run(debug=True)
