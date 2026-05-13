🚀 Combat UAV Autonomous Target Detection and Lock-On System

This project is an AI-powered autonomous target detection and lock-on algorithm developed in accordance with the TEKNOFEST Combat UAV competition requirements. The system tracks opponent UAVs in real time and enforces the lock-on criteria (size, duration, zone) specified in the competition rulebook.

🛠 Technical Specifications



Model Architecture: YOLO11s (Ultralytics)

Dataset: A custom dataset expanded to 17,000 (17k) images using Data Augmentation techniques applied to the original data.

Training: 100 Epochs

Hardware Acceleration: Trained locally using an NVIDIA GPU with CUDA Toolkit.

Advanced Filtering: A confidence threshold of 0.62 minimizes false detections (antennas, birds, etc.).



📐 Algorithm and Lock-On Logic

In line with career goals focused on autonomous systems and aviation, the project incorporates the following logical layers:



5.8% Size Threshold: Applies the rulebook's 5% limit with a safety margin to minimize the risk of penalty.

Fault-Tolerant Counter: A Frame-Counting mechanism that preserves the lock-on state during brief target loss or evasive maneuvers (up to 1 second).

Target Strike Zone (AV): Validates that lock-on only occurs within the central region of the screen (at the coordinates defined in the rulebook).



📁 Project Structure

├── assets/             # Test results and sample output images

├── main.py             # Main tracking and lock-on algorithm

├── bilalucar\_v2b.pt    # Trained YOLO11s model weights (100 Epochs)

└── README.md           # Project documentation

⚙️ Installation and Requirements

1\. Required Libraries

bashpip install ultralytics opencv-python

2\. CUDA Setup (For GPU Usage)

For real-time inference speed and high performance, an NVIDIA GPU and CUDA Toolkit (e.g. 11.8 or 12.1) must be installed on your system.

🚀 Usage



Download the project and make sure bilalucar\_v2b.pt is in the root directory.

Add the video file (.mp4) you want to test to the folder.

Update the VIDEO\_YOLU variable in main.py with your video's filename.

Run the script: python main.py



📊 Examples (Assets)

Visual examples demonstrating the system's operation can be found in the assets/ folder:



Rulebook Compliance: Visualization of the target strike zone.

Antenna Filtering: Distinguishing deceptive objects from real targets.

LOCKED State: Lock-on confirmation after 4 seconds of successful tracking.





Developed by: Bilal Uçar

