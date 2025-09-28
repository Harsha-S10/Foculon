import cv2
import time
from pynput import keyboard
from threading import Thread
from plyer import notification
import csv
from datetime import datetime

# Config
INACTIVITY_LIMIT = 20  # seconds

last_active_time = time.time()
distraction_count = 0
face_detected = True

# Load face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def check_face():
    global last_active_time, face_detected
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) > 0:
            face_detected = True
            last_active_time = time.time()
            # Draw rectangles on detected faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x,y), (x+w, y+h), (255,0,0), 2)
        else:
            face_detected = False
        
        cv2.imshow('Face Detection - Press Q to Quit', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


def on_press(key):
    global last_active_time
    last_active_time = time.time()

def monitor_inactivity():
    global last_active_time, distraction_count
    while True:
        inactive_time = time.time() - last_active_time
        if inactive_time > INACTIVITY_LIMIT:
            distraction_count += 1
            send_alert(inactive_time)
            log_distraction()
            last_active_time = time.time()  # reset to avoid spamming
        time.sleep(10)


def send_alert(idle_time):
    notification.notify(
        title="⚠️ Focus Alert",
        message=f"You've been inactive for {int(idle_time)} seconds, Concentrate!",
        timeout=5
    )

def log_distraction():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("distractions.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([now, "Inactivity Detected"])

# Start threads
face_thread = Thread(target=check_face, daemon=True)
inactivity_thread = Thread(target=monitor_inactivity, daemon=True)
keyboard_listener = keyboard.Listener(on_press=on_press)

face_thread.start()
inactivity_thread.start()
keyboard_listener.start()

print("Foculon is running. Press Ctrl+C to stop.")
keyboard_listener.join()