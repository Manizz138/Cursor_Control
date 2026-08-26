import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time
import math

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0  # Remove artificial PyAutoGUI lag

cam_w, cam_h = 640, 480
screen_w, screen_h = pyautogui.size()

# Active area for virtual trackpad
frame_r = 100 # Frame reduction
active_w = cam_w - 2 * frame_r
active_h = cam_h - 2 * frame_r

# Smoothing settings
SMOOTHING_FACTOR = 0.4  # Lower = smoother but more delay, Higher = more responsive but jittery
prev_cursor_x, prev_cursor_y = screen_w / 2, screen_h / 2
is_tracking = False

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8, min_tracking_confidence=0.8)

cap = cv2.VideoCapture(0)
cap.set(3, cam_w)
cap.set(4, cam_h)

last_click_time = 0
last_action_time = 0
ACTION_COOLDOWN = 0.5 # Cooldown between distinct actions to prevent spamming
PINCH_THRESHOLD = 40  # Distance in pixels to trigger a click

def fingers_up(landmarks):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    up = []
    
    # Thumb (less reliable due to hand flipping, but we calculate it)
    if landmarks[4].x < landmarks[3].x:
        up.append(True)
    else:
        up.append(False)
        
    # Other fingers
    for tip, pip in zip(tips, pips):
        up.append(landmarks[tip].y < landmarks[pip].y)
    return up  # [thumb, index, middle, ring, pinky]

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    # Draw Active Area Box
    cv2.rectangle(frame, (frame_r, frame_r), (cam_w - frame_r, cam_h - frame_r), (255, 0, 255), 2)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            lm = hand_landmarks.landmark
            up = fingers_up(lm)
            
            # Key landmarks
            index_tip = lm[8]
            thumb_tip = lm[4]
            middle_tip = lm[12]
            
            now = time.time()

            # Coordinates in pixels
            ix, iy = int(index_tip.x * cam_w), int(index_tip.y * cam_h)
            tx, ty = int(thumb_tip.x * cam_w), int(thumb_tip.y * cam_h)
            mx, my = int(middle_tip.x * cam_w), int(middle_tip.y * cam_h)

            cv2.circle(frame, (ix, iy), 10, (0, 255, 0), cv2.FILLED)
            
            # Distance between thumb and index for pinching
            pinch_dist = math.hypot(ix - tx, iy - ty)
            is_pinching = pinch_dist < PINCH_THRESHOLD
            
            # Calculate absolute mapped coordinates for movement
            screen_x = np.interp(ix, (frame_r, cam_w - frame_r), (0, screen_w))
            screen_y = np.interp(iy, (frame_r, cam_h - frame_r), (0, screen_h))

            if not is_tracking:
                prev_cursor_x, prev_cursor_y = screen_x, screen_y
                is_tracking = True

            # Apply Exponential Moving Average (EMA) for smoothness
            curr_cursor_x = prev_cursor_x + (screen_x - prev_cursor_x) * SMOOTHING_FACTOR
            curr_cursor_y = prev_cursor_y + (screen_y - prev_cursor_y) * SMOOTHING_FACTOR
            
            # --- GESTURES ---

            # 1. LEFT CLICK (Pinch Thumb and Index together)
            if is_pinching:
                cv2.circle(frame, (ix, iy), 10, (0, 0, 255), cv2.FILLED)
                cv2.circle(frame, (tx, ty), 10, (0, 0, 255), cv2.FILLED)
                cv2.line(frame, (ix, iy), (tx, ty), (0, 0, 255), 3)
                
                if now - last_action_time > ACTION_COOLDOWN:
                    pyautogui.click()
                    cv2.putText(frame, "LEFT CLICK", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    last_action_time = now

            # 2. MOVE (Only Index up)
            elif up[1] and not up[2] and not up[3] and not up[4]:
                pyautogui.moveTo(int(curr_cursor_x), int(curr_cursor_y))
                cv2.putText(frame, "MOVE", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                prev_cursor_x, prev_cursor_y = curr_cursor_x, curr_cursor_y

            # 3. RIGHT CLICK (Index and Pinky up)
            elif up[1] and not up[2] and not up[3] and up[4]:
                if now - last_action_time > ACTION_COOLDOWN:
                    pyautogui.rightClick()
                    cv2.putText(frame, "RIGHT CLICK", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)
                    last_action_time = now

            # 4. SCROLL UP (Open Palm)
            elif up[1] and up[2] and up[3] and up[4]:
                if now - last_action_time > 0.1: # Faster cooldown for smooth scrolling
                    pyautogui.scroll(10) # positive is usually UP on windows/linux
                    cv2.putText(frame, "SCROLL UP", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 165, 0), 2)
                    last_action_time = now

            # 5. SCROLL DOWN (Index and Middle up)
            elif up[1] and up[2] and not up[3] and not up[4]:
                if now - last_action_time > 0.1:
                    pyautogui.scroll(-10) # negative is usually DOWN
                    cv2.putText(frame, "SCROLL DOWN", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 100, 0), 2)
                    last_action_time = now

    else:
        is_tracking = False

    cv2.imshow("Gesture Control", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()