import os
import tkinter as tk
import cv2
import mediapipe as mp
from threading import Thread

os.system('cls')

class VirtualHardware:
    def __init__(self):
        self.led_state = False
        
    def write(self, data):
        self.led_state = bool(int(data.decode('utf-8')))
        print(f"LED State: {'ON' if self.led_state else 'OFF'}")

hardware = VirtualHardware()

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(static_image_mode=False, 
                      max_num_hands=1,
                      min_detection_confidence=0.7, 
                      
                      min_tracking_confidence=0.7)

def redLED(status):
    hardware.write(bytes(str(status), 'utf-8'))
    led_indicator.config(bg='red' if status else 'gray')

def hand_detection():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FPS, 30)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Ignoring empty frame.")
            break

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        if results.multi_hand_landmarks:
             
            for hand_landmarks in results.multi_hand_landmarks:
                z_coords = [landmark.z for landmark in hand_landmarks.landmark]
                avg_z = sum(z_coords) / len(z_coords)

                if avg_z < -0.05:
                    redLED(1)  
                else:
                    # redLED(0)   
                    pass
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        else:
            redLED(0)  

        cv2.imshow('Hand Detection', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

Thread(target=hand_detection, daemon=True).start()

win = tk.Tk()
win.title('Hand Detection Demo')
win.minsize(300, 100)

# Create main frame with padding
main_frame = tk.Frame(win, padx=10, pady=10)
main_frame.pack(expand=True, fill='both')

# Add LED indicator
led_indicator = tk.Label(main_frame, width=2, height=1, bg='gray')
led_indicator.pack(pady=5)

# Status label
status_label = tk.Label(main_frame, text='Hand Detection Active', font='calibri', fg='blue')
status_label.pack(pady=5)

# Control button
btn = tk.Button(main_frame, text='Toggle LED', font='calibri 12 bold', 
                bg='#FF6666', command=lambda: redLED(0))
btn.pack(pady=5)

# Add quit button
quit_btn = tk.Button(main_frame, text='Quit', font='calibri 12', 
                     command=win.destroy)
quit_btn.pack(pady=5)

win.mainloop()