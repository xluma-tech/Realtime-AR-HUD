# 🤖 Jarvis AR - 3D Model Processor

Advanced AR system with hand gesture controls for 3D model manipulation, inspired by Iron Man's Jarvis interface.

## ✨ Features

### 🎯 Core Functionality
- **Universal File Support**: Upload any 3D (OBJ, STL, PLY, GLB, GLTF, FBX) or 2D (PNG, JPG) file
- **Auto-Conversion**: Automatically converts all files to optimized GLB format
- **Mesh Analysis**: Deep analysis of mesh structure (vertices, faces, edges, volume, etc.)
- **Real-time AR**: Live camera feed with 3D model overlay

### 👋 Hand Gestures (Jarvis-Style)
- **👆 POINT**: Select objects or delete by pointing at recycle bin
- **🤏 PINCH**: Zoom in/out by pinching thumb and index finger
- **✊ GRAB**: Rotate model by closing fist
- **✋ OPEN PALM**: Reset model position and rotation
- **👉 MOVE**: Move model by pointing with index finger

### 🎨 UI Elements
- **Recycle Bin**: Bottom-right corner - point at it to delete current model
- **Multi-Model Support**: Load multiple models and switch between them
- **Fullscreen Mode**: Immersive AR experience
- **Smooth Animations**: Fluid gesture-based interactions

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
```cmd
setup_and_run.bat
```

### Option 2: Manual Setup
```cmd
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python camera2.py
```

## 🎮 Controls

### Keyboard Shortcuts
- **SPACE**: Open file dialog to load 3D/2D file
- **TAB**: Switch between loaded models
- **F**: Toggle fullscreen mode
- **ESC**: Exit application

### Hand Gestures
Use your hand in front of the camera to control models naturally:
- Hold your hand open and move to position the model
- Pinch to zoom
- Make a fist to rotate
- Point at the recycle bin (bottom-right) to delete

## 📁 File Structure

```
project/
├── camera2.py           # Main application
├── requirements.txt     # Python dependencies
├── setup_and_run.bat   # Automated setup script
├── models/             # Converted GLB files (auto-created)
├── bin/                # Recycle bin for deleted models (auto-created)
└── venv/               # Virtual environment (auto-created)
```

## 🔧 Technical Details

### Supported Formats

**3D Models:**
- OBJ, STL, PLY, DAE, GLTF, GLB, FBX, 3DS

**2D Images:**
- PNG, JPG, JPEG, BMP, SVG
- Automatically converted to textured 3D planes

### Mesh Analysis
Each loaded model is analyzed for:
- Vertex count
- Face count
- Edge count
- Bounding box
- Center of mass
- Volume (if watertight)
- Surface area
- Watertight status
- Convex hull properties

### Technologies
- **OpenCV**: Camera capture and image processing
- **MediaPipe**: Hand tracking and gesture recognition
- **PyOpenGL**: 3D rendering
- **Trimesh**: 3D mesh processing and conversion
- **Pygame**: Window management and event handling

## 🎯 Use Cases

1. **3D Model Review**: Quickly preview and analyze 3D models
2. **Format Conversion**: Batch convert models to GLB
3. **AR Presentation**: Present 3D models in augmented reality
4. **Gesture Control Demo**: Showcase natural UI interactions
5. **Educational Tool**: Learn 3D graphics and hand tracking

## 🐛 Troubleshooting

**Camera not working:**
- Check if another application is using the camera
- Try changing camera index in code (line: `cv2.VideoCapture(0)`)

**Hand gestures not detected:**
- Ensure good lighting
- Keep hand within camera frame
- Adjust `min_detection_confidence` in code

**Model not loading:**
- Check file format is supported
- Ensure file is not corrupted
- Check console for error messages

## 📝 Notes

- First run will take longer due to dependency installation
- GLB files are cached in `models/` folder for faster reloading
- Deleted models are moved to `bin/` folder (not permanently deleted)
- Camera feed is mirrored for intuitive interaction

## 🎨 Customization

Edit `camera2.py` to customize:
- Window size: `WINDOW_WIDTH`, `WINDOW_HEIGHT`
- Camera resolution: `CAP_WIDTH`, `CAP_HEIGHT`
- Gesture sensitivity: Adjust thresholds in `HandGestureDetector`
- Colors: Modify color constants at top of file
- Auto-rotation speed: Change rotation increment in render loop

---

**Enjoy your Jarvis-style AR experience! 🚀**
