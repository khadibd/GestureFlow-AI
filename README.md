# GestureFlow AI - Real-Time Gesture-Controlled Computer

[![CI](https://github.com/khadibd/GestureFlow-AI/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/khadibd/GestureFlow-AI/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-18%20Passed-brightgreen)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D4)
![MediaPipe](https://img.shields.io/badge/MediaPipe-1.3.0-00897B)
![Version](https://img.shields.io/badge/Version-1.0.0-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A real-time computer vision desktop application that enables touchless human-computer interaction through natural hand gestures.

**Python | OpenCV | MediaPipe | NumPy | CustomTkinter | PyAutoGUI**

## Project Overview

GestureFlow AI transforms webcam-based hand tracking into an interactive computer control system. It allows users to control mouse movement, perform clicks, drag objects, scroll through documents and execute keyboard shortcuts without physically touching a mouse or keyboard.

The project combines computer vision, geometric feature extraction, adaptive filtering, temporal gesture stabilization and desktop software engineering.

## Key Features

- Real-time detection of 21 hand landmarks.
- Gesture-controlled cursor movement.
- Pinch-based clicking and dragging.
- Two-finger vertical scrolling.
- Gesture-based keyboard shortcuts.
- Joint-angle-based finger recognition.
- Adaptive cursor smoothing.
- Temporal gesture stabilization.
- Pinch detection with hysteresis.
- Gesture-based pause and resume.
- Emergency fail-safe mechanism.
- Interactive desktop dashboard.
- Adjustable scrolling speed and cursor responsiveness.
- Real-time performance monitoring.
- CSV benchmark export.
- Automated unit and integration tests.

## Supported Gestures

| Gesture | Action |
|---|---|
| Index finger extended | Move cursor |
| Thumb-index pinch | Click and drag |
| Index and middle fingers | Scroll |
| Index, middle and ring fingers | Copy |
| Four fingers extended | Paste |
| Index and pinky fingers | Undo |
| Middle and ring fingers | Switch window |
| Closed fist held | Pause or resume |

## System Architecture

The application follows a modular architecture that separates computer vision, gesture interpretation, temporal filtering, session management, operating system control and graphical interface components.

Webcam → Hand Landmark Detection → Gesture Recognition → Temporal Stabilization → Session Management → Mouse and Keyboard Actions

The desktop dashboard communicates with a reusable vision engine and provides live monitoring, configuration and performance statistics.


```mermaid
flowchart TD

    A[Webcam Input] --> B[MediaPipe Hand Landmarker]

    B --> C[21 Hand Landmarks]

    C --> D[Geometric Feature Extraction]

    D --> E[Gesture Recognition]

    E --> F[Temporal Stabilization]

    F --> G[Session Controller]

    G --> H{Control Enabled?}

    H -->|Yes| I[Cursor Controller]

    H -->|Yes| J[Keyboard Controller]

    H -->|No| K[Monitoring Only]

    I --> L[Adaptive Cursor Filtering]

    L --> M[Operating System]

    J --> M

    B --> N[Performance Monitor]

    E --> N

    N --> O[Benchmark CSV]

    P[CustomTkinter Dashboard] <--> Q[Vision Engine]

    Q --> B

    Q --> G

    Q --> N
```


## Technical Implementation

### Hand Landmark Detection

MediaPipe Hand Landmarker Tasks API extracts 21 hand landmarks from webcam frames in real time.

### Gesture Recognition

Finger states are classified using geometric relationships and joint angles. Pinch gestures are detected using normalized fingertip distances and hysteresis thresholds.

### Adaptive Cursor Filtering

The cursor smoothing factor changes dynamically according to the distance between the current cursor position and the target position, balancing responsiveness and precision.

### Temporal Stabilization

Consecutive-frame confirmation reduces gesture classification fluctuations and accidental mode transitions.

### Performance Monitoring

The benchmarking module records:

- Frame processing time.
- Camera capture time.
- Hand detection time.
- Gesture recognition time.
- Average FPS.
- P95 processing latency.
- Process CPU utilization.
- Memory consumption.

## Installation

Clone the repository:

```bash
git clone https://github.com/khadibd/GestureFlow-AI.git
cd GestureFlow-AI
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```



Ensure that the MediaPipe `hand_landmarker.task` model is available in the project root.

Run the application:

```bash
python main.py
```

## Usage

1. Start the application.
2. Select Start Camera.
3. Enable computer control using Resume Control.
4. Perform supported hand gestures.
5. Adjust cursor responsiveness and scrolling speed using the dashboard.
6. Pause or stop the camera when necessary.

Move the physical mouse to a screen corner to activate the PyAutoGUI emergency fail-safe.

## Performance Evaluation

Benchmark results will be documented using measurements collected from the application.

| Metric | Measured result |
|---|---|
| Average FPS | Pending measurement |
| Average processing latency | Pending measurement |
| P95 processing latency | Pending measurement |
| Gesture recognition accuracy | Pending measurement |
| Average CPU utilization | Pending measurement |
| Peak memory consumption | Pending measurement |

Results depend on hardware, camera configuration, lighting and test conditions.

## Automated Testing

Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

Run the test suite:

```bash
python -m pytest tests/ -v
```

## Docker & Continuous Integration

GestureFlow AI provides a containerized, headless computer vision environment for reproducible testing and automated validation.

### Build the Docker image

```bash
docker build -t gestureflow-ai:1.0.0 .
```

### Run automated tests

```bash
docker run --rm gestureflow-ai:1.0.0
```

### Run inference integration tests

```bash
docker run --rm gestureflow-ai:1.0.0 python -m pytest tests/test_inference.py -v -p no:cacheprovider
```

### Run the container with security restrictions

```bash
docker run --rm \
  --read-only \
  --tmpfs /tmp \
  --network none \
  --cap-drop ALL \
  --security-opt no-new-privileges=true \
  gestureflow-ai:1.0.0
```

### Container security

- Non-root execution using UID 10001
- Digest-pinned Python base image
- Version-locked Python dependencies
- Read-only filesystem compatibility
- Offline inference validation
- Linux capability restrictions
- Automated dependency consistency checks

### Continuous Integration

GitHub Actions automatically validates the Docker configuration, builds the container, checks dependencies, executes automated tests and verifies restricted container execution.

### Scope and limitations

The Docker environment supports headless testing and AI inference validation. The interactive desktop application, webcam integration and operating-system mouse and keyboard control run natively on Windows.

## Continuous Integration Architecture

```mermaid
flowchart TD
    A[Local Development - PyCharm] --> B[Git Commit]
    B --> C[GitHub Repository]
    C --> D[GitHub Actions]
    D --> E[Dockerfile Validation]
    E --> F[Build Docker Image]
    F --> G[Dependency Validation]
    G --> H[Non-root Verification]
    H --> I[Unit and Integration Tests]
    I --> J[Restricted Security Tests]
    J --> K[CI Validation Report]
```

## Limitations

- Recognition performance depends on lighting and hand visibility.
- Extreme out-of-plane hand rotations may reduce recognition accuracy.
- The current gesture classifier uses geometric rules rather than a separately trained gesture classification model.
- The application is primarily designed for Windows and primary-screen interaction.
- Software processing latency does not represent complete physical gesture-to-screen latency.

## Security & DevSecOps

GestureFlow AI implements a hardened, multi-stage Docker architecture for reproducible headless computer vision inference and automated testing.

### Security Features

- Independent builder and runtime stages
- Digest-pinned base images
- Locked Python dependencies
- Non-root container execution
- Read-only filesystem compatibility
- Restricted offline execution
- Linux capability restrictions
- Removal of pip and ensurepip from the runtime
- Trivy vulnerability assessment
- CycloneDX 1.7 Software Bill of Materials
- Automated GitHub Actions validation

### Security Engineering Results

| Metric | Result |
|---|---:|
| Automated regression tests | 18/18 passed |
| Restricted execution tests | 18/18 passed |
| Multi-stage Docker disk usage | 1.36 GB |
| Docker content size | 325 MB |
| SBOM components | 166 |
| Previous validated security findings reduction | 14.33% |
| Previous validated Python findings reduction | 100% |

Security findings are documented transparently. Remaining operating system vulnerabilities are subject to ongoing monitoring and remediation when compatible fixes become available.

The Docker environment supports headless inference and testing. Desktop gesture control runs natively on Windows.

## Future Improvements

- Three-dimensional gesture feature extraction.
- Trainable custom gesture recognition.
- Multithreaded video processing.
- User-specific gesture calibration.
- Persistent configuration profiles.
- Multi-monitor support.
- Accessibility-focused interaction features.

## Application Areas

- Touchless human-computer interaction.
- Contactless industrial interfaces.
- Smart presentation control.
- Human-machine interfaces.
- Computer vision research and prototyping.
- Accessibility-oriented interaction research.

## *License*

## License

The original GestureFlow AI source code is licensed under the
MIT License. See the [LICENSE](LICENSE) file for details.

Third-party libraries and pre-trained models are subject
to their respective licenses and distribution terms.

Copyright (c) 2026 Khadija Bouadi.

## 👩‍💻 Author

Eng. Khadija Bouadi

## 📧 Contact

For any queries, reach out to:

GitHub: @khadibd

Email: khadibd00@gmail.com
