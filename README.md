# 🖐️🎤 Virtual Hand & Voice Controlled Keyboard

A real-time **touchless virtual keyboard** that allows users to type using **hand gestures** and **voice input**. Built using **OpenCV**, **MediaPipe**, and **Speech Recognition**, this project demonstrates an intuitive Human–Computer Interaction (HCI) system without physical contact.

---

## 📌 Features

* ✋ **Hand Gesture Typing** using MediaPipe hand landmarks
* ⌨️ **On-screen QWERTY Keyboard** with realistic key proportions
* 🖐️ **Multi-hand Support** (up to 2 hands)
* ⏱️ **Hover-based Key Press Detection** for touchless typing
* 🔠 **Caps Lock & Shift Key Handling**
* 🎤 **Voice Input Integration** using Speech Recognition
* 🎨 **Real-time Visual Feedback** (highlighted keys & fingertip markers)

---

## 🛠️ Technologies Used

* **Python**
* **OpenCV** – video capture & rendering
* **MediaPipe Hands** – hand landmark detection
* **SpeechRecognition** – voice-to-text input
* **NumPy** (implicit dependency via OpenCV)

---

## 📂 Project Structure

```
Touch-Free Smart Keyboard/
│
├── virtual_keyboard.py   # Main application script
├── README.md             # Project documentation
└── requirements.txt      # Required Python libraries
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Nikhitha-pvt/Touch-Free-Smart-Keyboard.git
```

### 2️⃣ Install Dependencies

```bash
pip install opencv-python mediapipe SpeechRecognition pyaudio
```

> ⚠️ **Note:** If `pyaudio` fails to install on Windows, install a precompiled wheel or use:

```bash
pip install pipwin
pipwin install pyaudio
```

---

## ▶️ How to Run

```bash
python virtual_keyboard.py
```

* Press **`q`** to exit the application.
* Allow **camera** and **microphone** access.

---

## 🧠 How It Works (High-Level)

1. Captures real-time video using OpenCV
2. Detects hand landmarks using MediaPipe Hands
3. Tracks fingertip positions to detect key hover
4. Registers key press after a short hover delay
5. Handles special keys like Shift, Caps, Backspace
6. Captures voice input and converts it to text
7. Displays both typed and spoken text on screen

---

## 🎯 Use Cases

* Touchless typing systems
* laser keyboards

---

## 👩‍💻 Author

**Nikhitha**
Computer Science Student | AI & ML Enthusiast

---

## 📜 License

This project is open-source and available under the **MIT License**.

---

⭐ If you like this project, consider giving it a star!
