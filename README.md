# 🎨 Air Drawing System

An interactive **Air Drawing Application** built with **Python, OpenCV, and MediaPipe** that allows users to draw in the air using hand gestures captured through a webcam. The system tracks hand landmarks in real-time and translates finger movements into digital drawings on a virtual canvas.

---

## 🚀 Features

* ✋ **Gesture-Based Controls**

  * ☝️ **Index Finger Only** → Draw on canvas
  * ✌️ **Index + Middle Fingers** → Selection mode for choosing colors
  * 🖐️ **All Five Fingers** → Eraser mode

* 🎨 **Multiple Color Palette**

  * Red
  * Green
  * Blue
  * Yellow
  * Purple
  * Orange
  * White
  * Eraser
  * Clear Canvas

* ✨ **Smooth Drawing**

  * Uses point buffering and averaging for smoother strokes.

* 🧹 **Eraser Tool**

  * Easily remove drawings using hand gestures.

* 🖥️ **Fullscreen Drawing Canvas**

  * Real-time drawing experience with webcam integration.

* 🖐️ **Real-Time Hand Tracking**

  * Powered by Google's MediaPipe Hands solution.

---

## 🛠️ Technologies Used

* **Python**
* **OpenCV**
* **MediaPipe**
* **NumPy**

---

## 📦 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/misbah-8996/air-drawing-system.git
cd air-drawing-system
```

### 2. Install Dependencies

```bash
pip install opencv-python mediapipe numpy
```

### 3. Run the Application

```bash
python air_drawing.py
```

---

## 🎮 How to Use

### Drawing Mode

Raise only your **index finger** and move it in the air to draw.

### Color Selection Mode

Raise your **index and middle fingers** together and hover over a color in the top palette.

### Eraser Mode

Raise **all five fingers** to erase parts of the drawing.

### Clear Canvas

Select the **CLEAR** option from the palette.

### Exit Application

Press:

```text
X
```

to close the application.

---

## 📂 Project Structure

```text
air-drawing-system/
│
├── air_drawing.py
├── README.md
└── requirements.txt
```

---

## 🔍 How It Works

1. Webcam captures live video.
2. MediaPipe detects and tracks hand landmarks.
3. Finger positions are analyzed to determine active gestures.
4. The application switches between:

   * Drawing Mode
   * Selection Mode
   * Eraser Mode
5. Drawing data is rendered on a virtual canvas and blended with the webcam feed.

---

## 🎯 Future Improvements

* Save drawings as images.
* Multi-hand support.
* Gesture-based shape drawing.
* Undo/Redo functionality.
* Adjustable brush sizes.
* Virtual whiteboard collaboration.

---

## 👨‍💻 Author

**Misbah Javed**

Software Developer | Computer Science Graduate

Interested in Computer Vision, Mobile Development, Networking, and AI-powered Applications.

---

## 📄 License

Feel free to use, modify, and distribute it for educational and personal projects.