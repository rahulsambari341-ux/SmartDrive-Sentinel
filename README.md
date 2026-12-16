# SmartDrive Sentinel 🚗

### Real-Time Driver Drowsiness Detection & Road Collision Risk Monitoring System

SmartDrive Sentinel is a Python-based intelligent driver safety monitoring system designed to detect driver drowsiness, monitor distraction, identify road objects, and assess potential collision risks in real time.

The system combines Computer Vision, Deep Learning, facial monitoring, and object detection to support safer driving through intelligent risk analysis and alert mechanisms.

---

## 📌 Project Overview

Driver fatigue, eye closure, distraction, and unexpected road obstacles can increase the risk of road accidents.

SmartDrive Sentinel aims to address these challenges through two major monitoring components:

- **Driver Monitoring:** Analyzes facial features, eye state, fatigue indicators, and head pose.
- **Road Monitoring:** Detects road objects and evaluates potential collision risks.

A Smart Decision Engine combines the monitoring results to determine safety conditions and trigger appropriate alerts.

---

## ✨ Key Features

### 1. Driver Drowsiness Detection
- Face monitoring using MediaPipe.
- Eye-state classification using a CNN model.
- Eye Aspect Ratio (EAR)-based monitoring.
- Hybrid eye-state detection.
- Fatigue assessment.

### 2. Driver Distraction Monitoring
- Head pose estimation.
- Driver attention monitoring.
- Distraction-related risk assessment.

### 3. Road Object Detection
- YOLOv8-based object detection.
- Real-time road object monitoring.
- Detection of objects relevant to collision-risk assessment.

### 4. Collision Risk Detection
- Road object analysis.
- Collision-risk evaluation.
- Risk information passed to the decision engine.

### 5. Smart Decision Engine
- Combines driver fatigue and road-risk information.
- Evaluates overall driving safety conditions.
- Supports intelligent alert decisions.

### 6. Alert and Event Monitoring
- Audio alerts for detected safety conditions.
- Voice alert functionality where configured.
- Event logging.

### 7. Web Dashboard
- Flask-based dashboard.
- Web interface for monitoring.
- Dashboard styling using HTML and CSS.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Image and video processing |
| MediaPipe | Face and facial landmark monitoring |
| TensorFlow / Keras | CNN eye-state classification |
| YOLOv8 | Road object detection |
| NumPy | Numerical operations |
| Flask | Web dashboard backend |
| HTML | Dashboard structure |
| CSS | Dashboard styling |

---

## 🏗️ Project Architecture

The system follows a modular architecture with two primary monitoring pipelines.

**Driver Monitoring Pipeline**

Camera Input → Face Monitoring → Eye-State Detection → Fatigue Analysis → Head Pose Monitoring

**Road Monitoring Pipeline**

Camera Input → YOLOv8 Object Detection → Road Object Analysis → Collision Risk Assessment

**Decision and Alert Pipeline**

Driver Monitoring Results + Road Monitoring Results → Smart Decision Engine → Alerts and Event Logging

---

## 📂 Project Structure

```text
SmartDrive_Sentinel/
│
├── dashboard/
│   ├── static/
│   │   └── style.css
│   │
│   ├── templates/
│   │   ├── index.html
│   │   └── index_backup.html
│   │
│   ├── app.py
│   └── app_backup.py
│
├── models/
│   └── eye_state_model.keras
│
├── modules/
│   ├── __init__.py
│   ├── alerts.py
│   ├── collision.py
│   ├── decision_engine.py
│   ├── event_logger.py
│   ├── eye_cnn.py
│   ├── face_monitor.py
│   ├── fatigue.py
│   ├── head_pose.py
│   ├── hybrid_detector.py
│   └── road_monitor.py
│
├── training/
│   ├── check_dataset.py
│   └── train_eye_cnn.py
│
├── .gitignore
├── main.py
├── requirements.txt
├── test_road.py
└── yolov8n.pt
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10
- Git
- VS Code or another Python IDE
- Webcam or compatible camera
- Windows, Linux, or macOS environment

### 1. Clone the Repository

```bash
git clone https://github.com/rahulsambari341-ux/SmartDrive-Sentinel.git
```

### 2. Navigate to the Project Directory

```bash
cd SmartDrive-Sentinel
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Application

### Run the Main Driver Monitoring System

```bash
python main.py
```

### Run the Flask Dashboard

Open another terminal, activate the virtual environment, and execute:

```bash
python dashboard/app.py
```

Open the local dashboard URL displayed in the terminal.

**Note:** The main monitoring system and Flask dashboard are separate entry points in this repository. Run them according to their configuration.

---

## 🧠 Machine Learning Models

This project uses the following model files:

| Model | Purpose |
|---|---|
| `eye_state_model.keras` | CNN-based eye-state classification |
| `yolov8n.pt` | YOLOv8 object detection |

The CNN model is used for eye-state analysis, while YOLOv8 is used for road object detection.

---

## 🔮 Future Enhancements

- Improve detection accuracy under different lighting conditions.
- Enhance driver distraction monitoring.
- Improve collision-risk prediction.
- Add more detailed dashboard analytics.
- Introduce additional testing and performance evaluation.
- Explore deployment on embedded and edge devices.


## 🏗️ System Architecture

The following diagram illustrates the logical workflow of SmartDrive Sentinel.

For the complete interactive architecture diagram and component descriptions, see:

[View System Architecture](architecture/system-architecture.md)




## 📸 Project Screenshots

### Driver Safety Monitoring Dashboard

![SmartDrive Sentinel Dashboard](screenshots/dashboard.png)

### Real-Time Driver Drowsiness Detection

![Drowsiness Detection](screenshots/drowsiness-detection.png)

---

## ⚠️ Disclaimer

SmartDrive Sentinel is an independent prototype developed for educational, research, and demonstration purposes.

It is not a certified automotive safety system and should not be used as a replacement for responsible driving, driver attention, or professional vehicle safety systems.

Detection accuracy may vary depending on lighting, camera quality, environmental conditions, and model performance.

---

## 🙏 Acknowledgments

This project uses open-source technologies and pretrained models, including:

- OpenCV
- MediaPipe
- TensorFlow / Keras
- Ultralytics YOLOv8
- Flask

All respective libraries, frameworks, and pretrained models remain subject to their own licenses and terms.

---

## 👨‍💻 Author

**SAMBARI RAHUL**

B.Tech – Computer Science and Engineering  
Specialization: Artificial Intelligence and Machine Learning

GitHub: https://github.com/rahulsambari341-ux

---

⭐ If you find this project interesting, consider starring the repository!

**SmartDrive Sentinel – Towards Safer Roads Through Intelligent Driver Monitoring.**
