from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import cv2
import mediapipe as mp
import numpy as np
import base64
import json

app = FastAPI(title="Real-time Hand Gesture Controller API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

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

@app.websocket("/ws/stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("Client connected to stream.")
    try:
        while True:
            data = await websocket.receive_text()
            
            # The data comes as a base64 string: "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
            encoded_data = data.split(',')[1]
            nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Convert BGR to RGB for MediaPipe
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = hands.process(img_rgb)
            
            response_data = {
                "gesture": "None",
                "landmarks": []
            }
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Convert landmarks to pixel coordinates relative to 1.0
                    for lm in hand_landmarks.landmark:
                        response_data["landmarks"].append({"x": lm.x, "y": lm.y, "z": lm.z})
                        
                    fingers = get_fingers_up(hand_landmarks)
                    total_fingers = sum(fingers)
                    
                    # Determine Gesture
                    if total_fingers == 5:
                        response_data["gesture"] = "PLAY / PAUSE"
                    elif total_fingers == 0:
                        response_data["gesture"] = "FIST"
                    elif fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                        # Index up, rest down -> Check swipe direction
                        index_tip = hand_landmarks.landmark[8]
                        index_mcp = hand_landmarks.landmark[5]
                        
                        if index_tip.x > index_mcp.x + 0.05:
                            response_data["gesture"] = "NEXT SLIDE (Right)"
                        elif index_tip.x < index_mcp.x - 0.05:
                            response_data["gesture"] = "PREV SLIDE (Left)"
                        else:
                            response_data["gesture"] = "POINTING"
                            
            await websocket.send_text(json.dumps(response_data))
            
    except WebSocketDisconnect:
        print("Client disconnected.")
    except Exception as e:
        print(f"Error processing frame: {e}")

@app.get("/health")
def health_check():
    return {"status": "ok"}
