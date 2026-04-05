<div align="center">

# 👁️ EchoSight (Occhio Sonoro)

### Real-Time Echolocation Assistive Device via ToF Sensor

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/-Raspberry_Pi-C51A4A?style=for-the-badge&logo=Raspberry-Pi&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Hardware](https://img.shields.io/badge/Sensor-Arducam_ToF-orange?style=for-the-badge)

</div>

---

## 📖 About The Project

**EchoSight** (originally _Occhio Sonoro_) is a hardware/software project I developed for the _Premio Sorint GFMarilli 2025_. The goal was to build a low-cost, portable system to help visually impaired individuals navigate obstacles using "digital echolocation".

## ✨ Key Features

- **📡 Time-of-Flight Mapping:** Uses an infrared Arducam ToF sensor for highly accurate depth mapping.
- **🎧 Spatial Audio Engine:** Dynamically alters audio frequency and volume based on proximity, panning the sound left or right depending on the obstacle's real-world position.
- **🧵 Multithreaded Architecture:** Runs camera input, audio generation, and terminal listening on independent threads to ensure zero audio lag.
- **🖥️ Debug GUI Mode:** A built-in OpenCV graphical interface to visualize the normalized depth map, toggleable live from the terminal.

### 🚀 Quick Start - Prerequisites

- A Raspberry Pi with an Arducam ToF module connected.
- Stereo Headphones.
- Python 3.8+ installed.
