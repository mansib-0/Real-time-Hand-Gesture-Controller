# Real-time Hand Gesture Controller

An AI-powered Python application that uses your computer's webcam to track hand gestures in real-time and map them to keyboard shortcuts. Ideal for controlling media players (YouTube, VLC) or presentation slides (PowerPoint, Google Slides) completely hands-free!

## Features
- **Play / Pause:** Open your hand completely (5 fingers up). Simulates the `Space` key.
- **Next Slide / Fast Forward:** Point your index finger to the right. Simulates the `Right Arrow` key.
- **Previous Slide / Rewind:** Point your index finger to the left. Simulates the `Left Arrow` key.
- Utilizes Google's **MediaPipe** for robust and fast hand tracking.

## Installation

1. Clone this repository:
```bash
git clone https://github.com/mansib-0/Real-time-Hand-Gesture-Controller.git
cd Real-time-Hand-Gesture-Controller
```

2. (Optional) Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the script:
```bash
python main.py
```
2. Make sure your webcam is enabled. A window will pop up showing the camera feed.
3. Perform the hand gestures in front of the camera to trigger keyboard events.
4. Press `q` while focused on the video window to quit the application.

*Note: For macOS users, you may need to grant your terminal or IDE accessibility permissions in System Settings -> Privacy & Security -> Accessibility to allow `pyautogui` to simulate key presses.*
