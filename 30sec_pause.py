# import os
# import tkinter as tk
# import cv2
# import mediapipe as mp
# from threading import Thread, Timer
# import serial.tools.list_ports
# import time
# import sqlite3
# from datetime import datetime

# # Clear console for Linux
# os.system('clear')

# # Initialize counter
# counter = 0

# # Database Setup
# def init_database():
#     conn = sqlite3.connect('snore_counter.db')
#     c = conn.cursor()
#     c.execute('''CREATE TABLE IF NOT EXISTS snore_events
#                  (id INTEGER PRIMARY KEY AUTOINCREMENT,
#                   count INTEGER,
#                   timestamp DATETIME)''')
#     conn.commit()
#     conn.close()

# def save_to_database(count):
#     conn = sqlite3.connect('snore_counter.db')
#     c = conn.cursor()
#     c.execute("INSERT INTO snore_events (count, timestamp) VALUES (?, ?)",
#               (count, datetime.now()))
#     conn.commit()
#     conn.close()

# # Initialize Mediapipe Hands
# mp_hands = mp.solutions.hands
# mp_drawing = mp.solutions.drawing_utils
# hands = mp_hands.Hands(static_image_mode=False, 
#                        max_num_hands=1, 
#                        min_detection_confidence=0.7, 
#                        min_tracking_confidence=0.7)

# # Serial Communication Setup
# serialInst = serial.Serial()
# ports = serial.tools.list_ports.comports()
# ports_list = [port.device for port in ports]

# # If there are multiple devices, you can select one (e.g., the first available)
# if ports_list:
#     selected_port = ports_list[0]  # Select the first available device
#     print(f"Using port: {selected_port}")
# else:
#     print("No serial port found.")
#     exit()  # Exit if no port is found

# serialInst.baudrate = 9600
# serialInst.port = selected_port
# serialInst.open()

# # State variables
# led_active = False  # Flag to track if LED is in the cooldown period
# cooldown_time = 31  # Cooldown time in seconds
# last_detection_time = 0  # Track the last detection time

# # LED Control Function
# def redLED(status):
#     global led_active
#     if status == 1 and led_active:
#         return  # Skip if in cooldown period
    
#     serialInst.write(bytes(str(status), 'utf-8'))
#     led_indicator.config(bg='red' if status else 'gray')
#     counter_label.config(text=f'Counter: {counter}')

#     if status == 1:
#         led_active = True
#         Timer(cooldown_time, reset_led_state).start()

# def reset_led_state():
#     global led_active
#     led_active = False

# # Hand Detection Function
# def hand_detection():
#     cap = cv2.VideoCapture(0)
#     cap.set(cv2.CAP_PROP_FPS, 30)
#     global counter, last_detection_time

#     while True:
#         ret, frame = cap.read()
#         if not ret or frame is None:
#             print("Error: Frame is empty. Check the camera connection.")
#             continue

#         current_time = time.time()
#         frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         results = hands.process(frame_rgb)

#         if results.multi_hand_landmarks:
#             for hand_landmarks in results.multi_hand_landmarks:
#                 z_coords = [landmark.z for landmark in hand_landmarks.landmark]
#                 avg_z = sum(z_coords) / len(z_coords)

#                 if avg_z < -0.08 and not led_active and (current_time - last_detection_time) >= cooldown_time:
#                     counter += 1
#                     last_detection_time = current_time
#                     redLED(1)
#                     save_to_database(counter)  # Save to database after each detection
                
#                 mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

#         cv2.imshow('Hand Detection', frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     cv2.destroyAllWindows()

# # Initialize database
# init_database()

# # Tkinter GUI Setup
# win = tk.Tk()
# win.title('Hand Detection Demo')
# win.minsize(300, 150)

# # Create main frame with padding
# main_frame = tk.Frame(win, padx=10, pady=10)
# main_frame.pack(expand=True, fill='both')

# # Add LED indicator
# led_indicator = tk.Label(main_frame, width=2, height=1, bg='gray')
# led_indicator.pack(pady=5)

# # Add counter label
# counter_label = tk.Label(main_frame, text=f'Counter: {counter}', font='calibri 14')
# counter_label.pack(pady=5)

# # Status label
# status_label = tk.Label(main_frame, text='Hand Detection Active', font='calibri', fg='blue')
# status_label.pack(pady=5)

# # Control button
# btn = tk.Button(main_frame, text='Toggle LED', font='calibri 12 bold', 
#                 bg='#FF6666', command=lambda: redLED(0))
# btn.pack(pady=5)

# # Add quit button
# quit_btn = tk.Button(main_frame, text='Quit', font='calibri 12', 
#                      command=win.destroy)
# quit_btn.pack(pady=5)

# # Start Hand Detection Thread
# Thread(target=hand_detection, daemon=True).start()

# win.mainloop()




import os
import tkinter as tk
import cv2
import mediapipe as mp
from threading import Thread, Timer
import serial.tools.list_ports
import time
import sqlite3
from datetime import datetime

# Clear console for Linux
os.system('clear')

# Initialize counters
counter = []  # Make this a list for multiple counters

# Database Setup
def init_database():
    conn = sqlite3.connect('snore_counter.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS snore_events
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  count INTEGER,
                  timestamp DATETIME)''')
    conn.commit()
    conn.close()

def save_to_database(count):
    conn = sqlite3.connect('snore_counter.db')
    c = conn.cursor()
    c.execute("INSERT INTO snore_events (count, timestamp) VALUES (?, ?)",
              (count, datetime.now()))
    conn.commit()
    conn.close()

# Initialize Mediapipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(static_image_mode=False, 
                       max_num_hands=1, 
                       min_detection_confidence=0.7, 
                       min_tracking_confidence=0.7)

# Serial Communication Setup
serialInst = []
ports = serial.tools.list_ports.comports()
ports_list = [port.device for port in ports]

# If there are multiple devices, you can select one (e.g., the first available)
if ports_list:
    print(f"Using ports: {ports_list}")
    for port in ports_list:
        serialInst.append(serial.Serial(port, baudrate=9600))
else:
    print("No serial port found.")
    exit()  # Exit if no port is found

# Initialize counters for each serial port (camera/device)
counter = [0] * len(serialInst)

# State variables
led_active = [False] * len(serialInst)  # Flag to track if LED is in the cooldown period for each device
cooldown_time = 31  # Cooldown time in seconds
last_detection_time = [0] * len(serialInst)  # Track the last detection time for each camera/device

# LED Control Function
def redLED(status, device_index):
    global led_active
    if status == 1 and led_active[device_index]:
        return  # Skip if in cooldown period
    
    serialInst[device_index].write(bytes(str(status), 'utf-8'))
    led_indicator[device_index].config(bg='red' if status else 'gray')
    counter_label[device_index].config(text=f'Counter: {counter[device_index]}')

    if status == 1:
        led_active[device_index] = True
        Timer(cooldown_time, reset_led_state, [device_index]).start()

def reset_led_state(device_index):
    global led_active
    led_active[device_index] = False

# Hand Detection Function
def hand_detection(camera_index, device_index):
    cap = cv2.VideoCapture(camera_index)
    cap.set(cv2.CAP_PROP_FPS, 30)
    global counter, last_detection_time

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            print(f"Error: Frame is empty for camera {camera_index}. Check the camera connection.")
            continue

        current_time = time.time()
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                z_coords = [landmark.z for landmark in hand_landmarks.landmark]
                avg_z = sum(z_coords) / len(z_coords)

                if avg_z < -0.08 and not led_active[device_index] and (current_time - last_detection_time[device_index]) >= cooldown_time:
                    counter[device_index] += 1
                    last_detection_time[device_index] = current_time
                    redLED(1, device_index)
                    save_to_database(counter[device_index])  # Save to database after each detection

                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        cv2.imshow(f'Hand Detection - Camera {camera_index}', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# Initialize database
init_database()

# Tkinter GUI Setup
win = tk.Tk()
win.title('Hand Detection Demo')
win.minsize(300, 150)

# Create main frame with padding
main_frame = tk.Frame(win, padx=10, pady=10)
main_frame.pack(expand=True, fill='both')

# Add LED indicators and counters for each device
led_indicator = []
counter_label = []

for i in range(len(serialInst)):
    # Create LED indicator
    led_label = tk.Label(main_frame, width=2, height=1, bg='gray')
    led_label.pack(pady=5)
    led_indicator.append(led_label)
    
    # Create counter label
    counter_lbl = tk.Label(main_frame, text=f'Counter: {counter[i]}', font='calibri 14')
    counter_lbl.pack(pady=5)
    counter_label.append(counter_lbl)

# Status label
status_label = tk.Label(main_frame, text='Hand Detection Active', font='calibri', fg='blue')
status_label.pack(pady=5)

# Control button to reset all LEDs
btn = tk.Button(main_frame, text='Toggle LED', font='calibri 12 bold', 
                bg='#FF6666', command=lambda: [redLED(0, i) for i in range(len(serialInst))])
btn.pack(pady=5)

# Add quit button
quit_btn = tk.Button(main_frame, text='Quit', font='calibri 12', 
                     command=win.destroy)
quit_btn.pack(pady=5)

# Start Hand Detection Threads
for i in range(len(serialInst)):
    Thread(target=hand_detection, args=(i, i), daemon=True).start()

win.mainloop()
