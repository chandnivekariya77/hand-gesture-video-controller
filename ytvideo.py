#run command:- python -u "d:\SEM-7\CVIP\Project\ytvideo.py"

import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Initialize webcam
cap = cv2.VideoCapture(0)

# Variables for gesture control
last_gesture_time = 0
gesture_cooldown = 1.0  # seconds between gestures

def count_fingers(hand_landmarks):
    """Count number of extended fingers"""
    finger_tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
    thumb_tip = 4
    
    fingers_up = 0
    
    # Check thumb (right hand logic; flip if using left hand)
    if hand_landmarks.landmark[thumb_tip].x < hand_landmarks.landmark[thumb_tip - 1].x:
        fingers_up += 1
    
    # Check other fingers
    for tip in finger_tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers_up += 1
    
    return fingers_up

def detect_gesture(hand_landmarks):
    """Detect gesture based on number of fingers"""
    fingers = count_fingers(hand_landmarks)
    
    if fingers == 1:
        return "Volume Down"
    elif fingers == 2:
        return "Volume Up"
    elif fingers == 3:
        return "Rewind 5s"       
    elif fingers == 4:
        return "Forward 5s"      
    elif fingers == 5:
        return "Play/Pause"
    else:
        return None

def execute_action(gesture):
    """Execute YouTube control actions"""
    if gesture == "Play/Pause":
        pyautogui.press('k')
        print("Play/Pause")
    
    elif gesture == "Forward 5s":
        pyautogui.press('right')  # forward 5 seconds
        print("Forward 5 seconds")
    
    elif gesture == "Rewind 5s":
        pyautogui.press('left')   # rewind 5 seconds
        print("Rewind 5 seconds")
    
    elif gesture == "Volume Up":
        pyautogui.press('up')
        print("Volume Up")
    
    elif gesture == "Volume Down":
        pyautogui.press('down')
        print("Volume Down")
    
    time.sleep(0.1)  # short delay

# Instructions
print("Gesture-Based YouTube Controller")
print("Gestures:")
print("  1 Finger = Volume Down")
print("  2 Fingers = Volume Up")
print("  3 Fingers = Rewind 5 seconds")
print("  4 Fingers = Forward 5 seconds")
print("  5 Fingers = Play/Pause")
print("Press 'q' to quit")
print("\nMake sure YouTube is open and active in your browser!")

# Main loop
while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break
    
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw landmarks
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Draw bounding box around hand
            h, w, _ = frame.shape
            x_coords = [int(lm.x * w) for lm in hand_landmarks.landmark]
            y_coords = [int(lm.y * h) for lm in hand_landmarks.landmark]
            x_min, x_max = min(x_coords), max(x_coords)
            y_min, y_max = min(y_coords), max(y_coords)
            cv2.rectangle(frame, (x_min-10, y_min-10), (x_max+10, y_max+10), (0,255,0), 2)
            
            # Detect gesture with cooldown
            current_time = time.time()
            if current_time - last_gesture_time > gesture_cooldown:
                gesture = detect_gesture(hand_landmarks)
                if gesture:
                    execute_action(gesture)
                    last_gesture_time = current_time
                    cv2.putText(frame, f"Gesture: {gesture}", (10, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # On-screen instructions
    cv2.putText(frame, "Press 'q' to quit", (10, frame.shape[0] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    cv2.imshow('Gesture Control', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
hands.close()
