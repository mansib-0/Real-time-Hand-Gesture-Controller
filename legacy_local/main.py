import cv2
import mediapipe as mp
import pyautogui
import time
import math

# Initialize MediaPipe Hand tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# Open webcam
cap = cv2.VideoCapture(0)

print("Starting Real-time Hand Gesture Controller...")
print("Gestures:")
print("- Open Hand (All fingers up) -> Play/Pause (Space)")
print("- Index Finger Pointing Right -> Next Slide / Skip (Right Arrow)")
print("- Index Finger Pointing Left -> Prev Slide / Rewind (Left Arrow)")
print("- Fist (All fingers down) -> Do Nothing")
print("Press 'q' to quit.")

# Cooldown to prevent spamming keys
last_action_time = time.time()
cooldown = 1.0  # seconds

def get_fingers_up(hand_landmarks):
    """
    Returns a list of 5 integers (0 or 1) representing whether each finger is up.
    Order: [Thumb, Index, Middle, Ring, Pinky]
    """
    fingers = []
    tip_ids = [4, 8, 12, 16, 20]
    
    # Thumb (compare x coords for right hand, simplified logic here)
    if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0] - 1].x:
        fingers.append(1)
    else:
        fingers.append(0)
        
    # Other 4 fingers (compare y coords)
    for id in range(1, 5):
        if hand_landmarks.landmark[tip_ids[id]].y < hand_landmarks.landmark[tip_ids[id] - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)
            
    return fingers

while cap.isOpened():
    success, img = cap.read()
    if not success:
        break
        
    # Flip image horizontally for a selfie-view display
    img = cv2.flip(img, 1)
    
    # Convert BGR to RGB
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Process the frame
    results = hands.process(img_rgb)
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            fingers = get_fingers_up(hand_landmarks)
            total_fingers = sum(fingers)
            
            current_time = time.time()
            if current_time - last_action_time > cooldown:
                # Play/Pause: 5 fingers up
                if total_fingers == 5:
                    pyautogui.press('space')
                    cv2.putText(img, "PLAY/PAUSE", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    last_action_time = current_time
                    
                # Swipe Right (Index up, thumb might be up or down, others down)
                elif fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                    # Check direction of index finger tip vs mcp
                    index_tip = hand_landmarks.landmark[8]
                    index_mcp = hand_landmarks.landmark[5]
                    
                    if index_tip.x > index_mcp.x + 0.05: # Pointing Right
                        pyautogui.press('right')
                        cv2.putText(img, "NEXT ->", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                        last_action_time = current_time
                    elif index_tip.x < index_mcp.x - 0.05: # Pointing Left
                        pyautogui.press('left')
                        cv2.putText(img, "<- PREV", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
                        last_action_time = current_time
                        
    cv2.imshow("Hand Gesture Controller", img)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
