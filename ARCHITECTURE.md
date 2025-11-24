# 🏗️ Jarvis AR - System Architecture

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     JARVIS AR SYSTEM                        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │         JarvisAR (Main App)             │
        │  - Event Loop                           │
        │  - State Management                     │
        │  - Rendering Pipeline                   │
        └─────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   INPUT      │    │  PROCESSING  │    │   OUTPUT     │
│   LAYER      │    │    LAYER     │    │   LAYER      │
└──────────────┘    └──────────────┘    └──────────────┘
```

---

## 🔄 Data Flow Diagram

```
┌─────────────┐
│   Camera    │
│   Feed      │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│  HandGesture        │
│  Detector           │
│  (MediaPipe)        │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  Gesture            │
│  Classification     │
│  (POINT/PINCH/etc)  │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐      ┌─────────────┐
│  Transform          │◄─────┤  Keyboard   │
│  Calculator         │      │  Input      │
└──────┬──────────────┘      └─────────────┘
       │
       ▼
┌─────────────────────┐
│  Smooth             │
│  Interpolation      │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  Model3D            │
│  Transformation     │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  OpenGL             │
│  Rendering          │
└──────┬──────────────┘
       │
       ▼
┌─────────────┐
│   Display   │
└─────────────┘
```

---

## 🧩 Component Architecture

### 1. Input Layer

```
┌────────────────────────────────────────────┐
│           INPUT COMPONENTS                 │
├────────────────────────────────────────────┤
│                                            │
│  ┌──────────────┐    ┌─────────────────┐  │
│  │   Camera     │    │    Keyboard     │  │
│  │   (OpenCV)   │    │    (Pygame)     │  │
│  └──────┬───────┘    └────────┬────────┘  │
│         │                     │            │
│         ▼                     ▼            │
│  ┌──────────────┐    ┌─────────────────┐  │
│  │ Hand Tracker │    │  Event Handler  │  │
│  │ (MediaPipe)  │    │  (Space/Tab/F)  │  │
│  └──────────────┘    └─────────────────┘  │
│                                            │
└────────────────────────────────────────────┘
```

### 2. Processing Layer

```
┌────────────────────────────────────────────┐
│        PROCESSING COMPONENTS               │
├────────────────────────────────────────────┤
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │      FileConverter                   │ │
│  │  - Format Detection                  │ │
│  │  - 3D → GLB Conversion              │ │
│  │  - 2D → 3D Plane Creation           │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │      MeshAnalyzer                    │ │
│  │  - Vertex/Face/Edge Count           │ │
│  │  - Bounds Calculation               │ │
│  │  - Volume/Area Measurement          │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │   HandGestureDetector                │ │
│  │  - Landmark Detection               │ │
│  │  - Distance Calculation             │ │
│  │  - Gesture Classification           │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │   TransformCalculator                │ │
│  │  - Position Mapping                 │ │
│  │  - Rotation Calculation             │ │
│  │  - Scale Adjustment                 │ │
│  └──────────────────────────────────────┘ │
│                                            │
└────────────────────────────────────────────┘
```

### 3. Output Layer

```
┌────────────────────────────────────────────┐
│         OUTPUT COMPONENTS                  │
├────────────────────────────────────────────┤
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │      Model3D Renderer                │ │
│  │  - Display List Creation            │ │
│  │  - Wireframe Rendering              │ │
│  │  - Solid Rendering                  │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │      Camera Background               │ │
│  │  - Texture Creation                 │ │
│  │  - 2D Quad Rendering                │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │      UI Overlay                      │ │
│  │  - Recycle Bin Icon                 │ │
│  │  - Hover Effects                    │ │
│  └──────────────────────────────────────┘ │
│                                            │
└────────────────────────────────────────────┘
```

---

## 🔧 Class Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    JarvisAR                             │
├─────────────────────────────────────────────────────────┤
│ - display: tuple                                        │
│ - cap: cv2.VideoCapture                                 │
│ - detector: HandGestureDetector                         │
│ - models: List[Model3D]                                 │
│ - recycle_bin: RecycleBin                               │
│ - active_model_idx: int                                 │
├─────────────────────────────────────────────────────────┤
│ + __init__()                                            │
│ + load_file()                                           │
│ + handle_gestures(gesture, data)                        │
│ + render_camera_background(frame)                       │
│ + run()                                                 │
│ + cleanup()                                             │
└─────────────────────────────────────────────────────────┘
                          │
                          │ uses
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Model3D      │  │HandGesture   │  │ RecycleBin   │
│              │  │Detector      │  │              │
├──────────────┤  ├──────────────┤  ├──────────────┤
│- path        │  │- mp_hands    │  │- x, y        │
│- mesh        │  │- hands       │  │- size        │
│- position    │  │- results     │  │- hover       │
│- rotation    │  ├──────────────┤  │- items       │
│- scale       │  │+ find_hands()│  ├──────────────┤
├──────────────┤  │+ get_gesture│  │+ check_hover │
│+ render()    │  │  ()          │  │+ add_item()  │
│+ update_     │  └──────────────┘  │+ render_2d() │
│  transform() │                    └──────────────┘
└──────────────┘

┌──────────────┐  ┌──────────────┐
│FileConverter │  │MeshAnalyzer  │
├──────────────┤  ├──────────────┤
│+ convert_to_ │  │+ analyze()   │
│  glb()       │  └──────────────┘
│+ image_to_3d_│
│  plane()     │
└──────────────┘
```

---

## 🎯 Gesture Recognition Pipeline

```
┌─────────────┐
│ Camera      │
│ Frame       │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ BGR → RGB           │
│ Conversion          │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ MediaPipe           │
│ Hand Detection      │
│ (21 Landmarks)      │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Extract Key Points: │
│ - Thumb Tip (4)     │
│ - Index Tip (8)     │
│ - Middle Tip (12)   │
│ - Ring Tip (16)     │
│ - Pinky Tip (20)    │
│ - Wrist (0)         │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Calculate:          │
│ - Distances         │
│ - Angles            │
│ - Positions         │
└──────┬──────────────┘
       │
       ├──► thumb_index_dist < 40? ──► PINCH
       │
       ├──► all_fingers_closed? ──► GRAB
       │
       ├──► all_fingers_extended? ──► OPEN_PALM
       │
       ├──► only_index_extended? ──► POINT
       │
       └──► default ──► MOVE
```

---

## 🔄 Rendering Pipeline

```
┌─────────────────────────────────────────────┐
│            RENDERING FRAME                  │
└─────────────────────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ glClear()             │
        │ (Clear buffers)       │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ Render Camera         │
        │ Background            │
        │ (2D Texture)          │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ Switch to 3D          │
        │ Perspective           │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ For each Model3D:     │
        │ - Apply Transform     │
        │ - Call Display List   │
        │ - Draw Wireframe      │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ Switch to 2D          │
        │ Orthographic          │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ Render UI:            │
        │ - Recycle Bin         │
        │ - Hover Effects       │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ pygame.display.flip() │
        │ (Swap buffers)        │
        └───────────────────────┘
```

---

## 📦 File Conversion Flow

```
┌─────────────┐
│ User Selects│
│ File        │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Detect Extension    │
└──────┬──────────────┘
       │
       ├──► .glb? ──► Copy to models/
       │
       ├──► .obj/.stl/.ply? ──┐
       │                      │
       ├──► .gltf/.fbx/.3ds? ─┤
       │                      │
       │                      ▼
       │              ┌──────────────┐
       │              │ Trimesh.load │
       │              └──────┬───────┘
       │                     │
       │                     ▼
       │              ┌──────────────┐
       │              │ Export GLB   │
       │              └──────┬───────┘
       │                     │
       ├─────────────────────┘
       │
       ├──► .png/.jpg? ──┐
       │                 │
       │                 ▼
       │         ┌──────────────────┐
       │         │ Load Image       │
       │         └──────┬───────────┘
       │                │
       │                ▼
       │         ┌──────────────────┐
       │         │ Create 3D Plane  │
       │         └──────┬───────────┘
       │                │
       │                ▼
       │         ┌──────────────────┐
       │         │ Apply Texture    │
       │         └──────┬───────────┘
       │                │
       │                ▼
       │         ┌──────────────────┐
       │         │ Export GLB       │
       │         └──────┬───────────┘
       │                │
       └────────────────┘
                │
                ▼
       ┌──────────────────┐
       │ Analyze Mesh     │
       └──────┬───────────┘
                │
                ▼
       ┌──────────────────┐
       │ Create Model3D   │
       └──────┬───────────┘
                │
                ▼
       ┌──────────────────┐
       │ Add to Scene     │
       └──────────────────┘
```

---

## 🎮 Event Handling Flow

```
┌─────────────────────────────────────────────┐
│              EVENT LOOP                     │
└─────────────────────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ pygame.event.get()    │
        └───────────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌──────────────┐      ┌──────────────┐
│ QUIT Event?  │      │ KEYDOWN?     │
└──────┬───────┘      └──────┬───────┘
       │                     │
       ▼                     ├──► SPACE? ──► load_file()
  Exit App                   │
                             ├──► TAB? ──► Switch Model
                             │
                             ├──► F? ──► Toggle Fullscreen
                             │
                             └──► ESC? ──► Exit App

┌─────────────────────────────────────────────┐
│           GESTURE EVENTS                    │
└─────────────────────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ detector.get_gesture()│
        └───────────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌──────────────┐      ┌──────────────┐
│ PINCH?       │      │ GRAB?        │
│ → Zoom       │      │ → Rotate     │
└──────────────┘      └──────────────┘
        │                       │
        ▼                       ▼
┌──────────────┐      ┌──────────────┐
│ OPEN_PALM?   │      │ POINT?       │
│ → Reset      │      │ → Select/Del │
└──────────────┘      └──────────────┘
        │                       │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ update_transform()    │
        └───────────────────────┘
```

---

## 💾 State Management

```
┌─────────────────────────────────────────────┐
│            APPLICATION STATE                │
├─────────────────────────────────────────────┤
│                                             │
│  ┌────────────────────────────────────┐    │
│  │  Camera State                      │    │
│  │  - cap: VideoCapture               │    │
│  │  - frame: ndarray                  │    │
│  └────────────────────────────────────┘    │
│                                             │
│  ┌────────────────────────────────────┐    │
│  │  Model State                       │    │
│  │  - models: List[Model3D]           │    │
│  │  - active_model_idx: int           │    │
│  │  - Each Model3D has:               │    │
│  │    * position: [x, y, z]           │    │
│  │    * rotation: [rx, ry, rz]        │    │
│  │    * scale: float                  │    │
│  └────────────────────────────────────┘    │
│                                             │
│  ┌────────────────────────────────────┐    │
│  │  Gesture State                     │    │
│  │  - last_gesture: str               │    │
│  │  - gesture_data: dict              │    │
│  │  - target_x, target_y: float       │    │
│  │  - cur_x, cur_y: float             │    │
│  └────────────────────────────────────┘    │
│                                             │
│  ┌────────────────────────────────────┐    │
│  │  UI State                          │    │
│  │  - recycle_bin.hover: bool         │    │
│  │  - recycle_bin.items: List[str]    │    │
│  └────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🔌 External Dependencies

```
┌─────────────────────────────────────────────┐
│         EXTERNAL LIBRARIES                  │
├─────────────────────────────────────────────┤
│                                             │
│  OpenCV (cv2)                               │
│  └─► Camera capture                         │
│  └─► Image processing                       │
│                                             │
│  MediaPipe (mp)                             │
│  └─► Hand tracking ML model                 │
│  └─► 21-point landmark detection            │
│                                             │
│  PyOpenGL (OpenGL.GL)                       │
│  └─► 3D rendering                           │
│  └─► Texture management                     │
│  └─► Display lists                          │
│                                             │
│  Pygame                                     │
│  └─► Window management                      │
│  └─► Event handling                         │
│  └─► Clock/timing                           │
│                                             │
│  Trimesh                                    │
│  └─► Mesh loading                           │
│  └─► Format conversion                      │
│  └─► Mesh analysis                          │
│                                             │
│  NumPy                                      │
│  └─► Array operations                       │
│  └─► Mathematical computations              │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🎯 Performance Optimization

```
┌─────────────────────────────────────────────┐
│      OPTIMIZATION STRATEGIES                │
├─────────────────────────────────────────────┤
│                                             │
│  1. Display Lists                           │
│     - Pre-compile geometry                  │
│     - Reduce CPU→GPU transfers              │
│     - 3-5x rendering speedup                │
│                                             │
│  2. Smooth Interpolation                    │
│     - Reduce jitter                         │
│     - Smooth visual experience              │
│     - Alpha blending (0.15)                 │
│                                             │
│  3. Texture Caching                         │
│     - Reuse camera textures                 │
│     - Delete after use                      │
│     - Prevent memory leaks                  │
│                                             │
│  4. Mesh Normalization                      │
│     - Scale to fit viewport                 │
│     - Center at origin                      │
│     - Consistent rendering                  │
│                                             │
│  5. Frame Rate Control                      │
│     - Target 30 FPS                         │
│     - clock.tick(30)                        │
│     - Consistent timing                     │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🔐 Error Handling

```
┌─────────────────────────────────────────────┐
│         ERROR HANDLING FLOW                 │
├─────────────────────────────────────────────┤
│                                             │
│  File Loading                               │
│  ├─► Invalid format → Print error           │
│  ├─► Corrupted file → Skip, continue        │
│  └─► Conversion fail → Log, return None     │
│                                             │
│  Camera Access                              │
│  ├─► No camera → Print error, exit          │
│  ├─► Frame read fail → Skip frame           │
│  └─► Permission denied → Print error        │
│                                             │
│  Hand Tracking                              │
│  ├─► No hands detected → Continue           │
│  ├─► Ambiguous gesture → Use default        │
│  └─► Tracking lost → Maintain last state    │
│                                             │
│  Rendering                                  │
│  ├─► OpenGL error → Log, continue           │
│  ├─► Display list fail → Recreate           │
│  └─► Texture error → Use fallback           │
│                                             │
└─────────────────────────────────────────────┘
```

---

This architecture provides a solid foundation for the Jarvis AR system, with clear separation of concerns, efficient data flow, and robust error handling.
