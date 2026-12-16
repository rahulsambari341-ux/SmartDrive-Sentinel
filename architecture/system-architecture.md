
# SmartDrive Sentinel – System Architecture

## System Workflow

```mermaid
flowchart TD
    A["Camera Input / Video Stream"]

    A --> B["Driver Monitoring"]
    A --> C["Road Monitoring"]

    subgraph DRIVER["Driver Monitoring Pipeline"]
        B --> D["Face Monitoring - MediaPipe"]
        D --> E["Eye State Detection - EAR + CNN"]
        E --> F["Fatigue and Yawning Analysis"]
        F --> G["Head Pose and Distraction Monitoring"]
    end

    subgraph ROAD["Road Monitoring Pipeline"]
        C --> H["Road Object Detection - YOLOv8"]
        H --> I["Road Object Analysis"]
        I --> J["Collision Risk Assessment"]
    end

    G --> K["Smart Decision Engine"]
    J --> K

    K --> L["Overall Safety Status"]

    L --> M["Alert System"]
    L --> N["Event Logger"]

    N --> O["Flask Dashboard"]
    M --> O
```

## Architecture Components

| Component | Technology / Module | Responsibility |
|---|---|---|
| Camera Input | OpenCV | Video input |
| Face Monitoring | MediaPipe | Face and facial landmark monitoring |
| Eye Detection | EAR + CNN | Eye-state analysis |
| Fatigue Analysis | Python | Driver fatigue assessment |
| Head Pose | Head Pose Module | Driver attention monitoring |
| Road Detection | YOLOv8 | Road object detection |
| Collision Detection | Collision Module | Collision-risk assessment |
| Decision Engine | Python | Combines monitoring results |
| Alert System | Audio / Voice | Safety alerts |
| Event Logger | Python | Records safety events |
| Dashboard | Flask, HTML, CSS | Displays monitoring information |

## System Description

SmartDrive Sentinel uses two primary monitoring pipelines: Driver Monitoring and Road Monitoring.

The Driver Monitoring pipeline analyzes facial information, eye state, fatigue indicators, and head pose.

The Road Monitoring pipeline detects road objects using YOLOv8 and evaluates collision-related risks.

The Smart Decision Engine combines the available monitoring results to determine the overall safety status. The system then uses its alert and event logging components, while the Flask dashboard provides a visual interface for monitoring.

**Note:** This diagram represents the intended logical architecture. Actual module connections should be verified against the implementation.
