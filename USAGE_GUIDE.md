# 🎮 Jarvis AR - Complete Usage Guide

## 🚀 Getting Started

### First Time Setup

1. **Run the automated setup:**
   ```cmd
   setup_and_run.bat
   ```
   This will:
   - Create a virtual environment
   - Install all dependencies
   - Launch the application

2. **Or manually:**
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python camera2.py
   ```

### Testing Installation

Run the test script to verify everything is installed:
```cmd
venv\Scripts\activate
python test_setup.py
```

### Creating Sample Models

Generate test 3D models:
```cmd
venv\Scripts\activate
python create_sample_models.py
```

This creates 7 sample models in `sample_models/` folder:
- cube.glb
- sphere.glb
- cylinder.glb
- torus.glb
- cone.glb
- capsule.glb
- vase.glb

---

## 🎯 Using the Application

### Loading Models

1. **Launch the app:**
   ```cmd
   python camera2.py
   ```

2. **Press SPACE** to open file dialog

3. **Select any supported file:**
   - 3D: `.obj`, `.stl`, `.ply`, `.glb`, `.gltf`, `.fbx`, `.3ds`
   - 2D: `.png`, `.jpg`, `.jpeg`, `.bmp`, `.svg`

4. **Model is automatically converted to GLB** and loaded

### Keyboard Controls

| Key | Action |
|-----|--------|
| **SPACE** | Open file dialog to load model |
| **TAB** | Switch between loaded models |
| **F** | Toggle fullscreen mode |
| **ESC** | Exit application |

---

## 👋 Hand Gesture Controls

### Setup Your Camera
- Position yourself 1-2 feet from the camera
- Ensure good lighting
- Keep your hand visible in the frame
- Use your dominant hand

### Gestures

#### 1. 👆 POINT (Index Finger Extended)
**How:** Extend only your index finger, keep others closed

**Actions:**
- Point at objects to select them
- Point at the recycle bin (bottom-right) to delete current model
- Move your hand to navigate

**Use Case:** Precision selection and deletion

---

#### 2. 🤏 PINCH (Thumb + Index Touch)
**How:** Bring thumb tip and index finger tip close together

**Actions:**
- Pinch and hold to zoom
- Move fingers apart = zoom out
- Move fingers together = zoom in

**Use Case:** Scale/zoom the 3D model

---

#### 3. ✊ GRAB (Closed Fist)
**How:** Close all fingers into a fist

**Actions:**
- Automatically rotates the model
- Hold fist to keep rotating
- Release to stop

**Use Case:** Rotate model to view from different angles

---

#### 4. ✋ OPEN PALM (All Fingers Extended)
**How:** Extend all five fingers, palm facing camera

**Actions:**
- Resets model position to center
- Resets rotation to default
- Resets scale to 1.0

**Use Case:** Reset view when model is off-screen or rotated awkwardly

---

#### 5. 👉 MOVE (Default)
**How:** Any hand position not matching above gestures

**Actions:**
- Move your hand to position the model
- Model follows your hand movement smoothly

**Use Case:** Position model anywhere in 3D space

---

## 🎨 UI Elements

### Recycle Bin (Bottom-Right Corner)
- **Location:** Bottom-right corner of screen
- **Color:** Gray (normal), Red (when hovering)
- **Function:** Delete current model
- **How to use:** 
  1. Make POINT gesture (index finger extended)
  2. Point at the bin
  3. Model is moved to `bin/` folder

### Model Info (Console)
When you load a model, detailed info is printed:
```
✓ Loaded model with 482 vertices
  Faces: 960, Edges: 1440
  Watertight: True
```

---

## 📁 File Management

### Directory Structure
```
project/
├── camera2.py              # Main application
├── requirements.txt        # Dependencies
├── setup_and_run.bat      # Auto-setup script
├── test_setup.py          # Test installation
├── create_sample_models.py # Generate samples
├── README.md              # Overview
├── USAGE_GUIDE.md         # This file
├── venv/                  # Virtual environment
├── models/                # Converted GLB files
├── sample_models/         # Sample test models
└── bin/                   # Deleted models (recycle bin)
```

### File Conversion
All loaded files are automatically converted to GLB format and saved in `models/` folder:
- Original: `my_model.obj`
- Converted: `models/my_model.glb`

### Recycle Bin
Deleted models are moved (not permanently deleted) to `bin/` folder:
- You can manually restore them by moving back to `models/`
- Empty the bin by deleting files in `bin/` folder

---

## 🔧 Advanced Features

### Mesh Analysis
Every loaded model is analyzed for:
- **Vertices:** Number of points in the mesh
- **Faces:** Number of triangular surfaces
- **Edges:** Number of connections between vertices
- **Bounds:** Min/max coordinates (bounding box)
- **Center:** Center of mass
- **Volume:** Internal volume (if watertight)
- **Surface Area:** Total surface area
- **Watertight:** Whether mesh is closed (no holes)
- **Convex:** Whether mesh is convex hull

### Multi-Model Support
- Load multiple models (press SPACE multiple times)
- Switch between them with TAB
- Each model maintains its own position/rotation/scale
- Delete individual models with recycle bin

### 2D to 3D Conversion
When you load a 2D image:
1. Image is converted to a textured 3D plane
2. Texture is mapped onto the plane
3. You can manipulate it like any 3D model

---

## 🐛 Troubleshooting

### Camera Issues

**Problem:** Camera not detected
```
Solution:
1. Check if camera is connected
2. Close other apps using camera (Zoom, Teams, etc.)
3. Try changing camera index in code:
   Line: self.cap = cv2.VideoCapture(0)
   Change 0 to 1 or 2
```

**Problem:** Camera feed is black
```
Solution:
1. Check camera permissions in Windows Settings
2. Restart the application
3. Try a different USB port
```

### Hand Tracking Issues

**Problem:** Gestures not detected
```
Solution:
1. Improve lighting (face a window or lamp)
2. Keep hand within camera frame
3. Move hand slower
4. Adjust detection confidence in code:
   min_detection_confidence=0.7 → 0.5
```

**Problem:** Gestures too sensitive
```
Solution:
1. Increase distance thresholds in code
2. Reduce hand movement speed
3. Keep hand steady
```

### Model Loading Issues

**Problem:** Model won't load
```
Solution:
1. Check file format is supported
2. Verify file is not corrupted
3. Check console for error messages
4. Try converting with external tool first
```

**Problem:** Model appears too small/large
```
Solution:
1. Use PINCH gesture to zoom
2. Model is auto-scaled to fit view
3. Check model's original scale
```

**Problem:** Model appears black/no texture
```
Solution:
1. Some formats don't include textures
2. Wireframe mode is always visible
3. Check original model has materials
```

### Performance Issues

**Problem:** Low FPS / Laggy
```
Solution:
1. Close other applications
2. Reduce camera resolution in code:
   CAP_WIDTH = 640 → 320
   CAP_HEIGHT = 480 → 240
3. Simplify 3D models (reduce polygon count)
4. Disable hand tracking temporarily
```

---

## 💡 Tips & Tricks

### Best Practices
1. **Lighting:** Use bright, even lighting for best hand tracking
2. **Background:** Plain backgrounds work better than busy ones
3. **Distance:** Stay 1-2 feet from camera
4. **Hand Position:** Keep hand centered in frame
5. **Smooth Movements:** Move hand slowly for better tracking

### Workflow Tips
1. **Load multiple models** before starting to work
2. **Use TAB** to quickly switch between models
3. **Use OPEN PALM** to reset when lost
4. **Practice gestures** before working with important models
5. **Keep bin visible** for quick deletion

### Performance Tips
1. **Close unused apps** to free resources
2. **Use smaller models** for better performance
3. **Reduce camera resolution** if needed
4. **Disable auto-rotation** if it's distracting (edit code)

---

## 🎓 Learning Resources

### Understanding the Code

**Main Components:**
1. `FileConverter` - Handles file format conversion
2. `MeshAnalyzer` - Analyzes mesh structure
3. `HandGestureDetector` - Recognizes hand gestures
4. `Model3D` - Renders 3D models
5. `RecycleBin` - UI element for deletion
6. `JarvisAR` - Main application class

**Key Technologies:**
- **OpenCV:** Camera capture and image processing
- **MediaPipe:** Hand tracking ML model
- **PyOpenGL:** 3D graphics rendering
- **Trimesh:** 3D mesh processing
- **Pygame:** Window and event management

### Customization

**Change Colors:**
```python
# Top of camera2.py
CYAN = (0, 1, 1)  # Change to your color
```

**Change Window Size:**
```python
WINDOW_WIDTH = 1280  # Your width
WINDOW_HEIGHT = 720  # Your height
```

**Change Gesture Sensitivity:**
```python
# In HandGestureDetector.get_gesture()
if thumb_index_dist < 40:  # Increase for less sensitive
```

**Change Auto-Rotation Speed:**
```python
# In JarvisAR.run()
model.rotation[1] += 0.5  # Increase for faster rotation
```

---

## 📞 Support

### Common Questions

**Q: Can I use this without a camera?**
A: Currently, camera is required. A demo mode could be added.

**Q: What's the maximum model size?**
A: Depends on your GPU. Most models under 100k vertices work fine.

**Q: Can I export modified models?**
A: Not currently, but feature could be added.

**Q: Does it work with VR headsets?**
A: No, but could be adapted for VR.

**Q: Can I use two hands?**
A: Currently single-hand only, but code supports 2 hands.

---

## 🎉 Have Fun!

Experiment with different models and gestures. The system is designed to be intuitive and fun to use. Think of yourself as Tony Stark working with Jarvis! 🤖

**Pro Tip:** Try loading the sample models first to get comfortable with the gestures before working with your own files.

---

**Made with ❤️ for 3D enthusiasts and AR developers**
