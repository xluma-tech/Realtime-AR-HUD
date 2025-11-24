import cv2
import mediapipe as mp
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import trimesh
import os
import json
from pathlib import Path
import tempfile
from tkinter import Tk, filedialog
import math

# ==========================================
# CONFIGURATION
# ==========================================
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
CAP_WIDTH = 640
CAP_HEIGHT = 480

# Colors
CYAN = (0, 1, 1)
WHITE = (1, 1, 1)
RED = (1, 0, 0)
GREEN = (0, 1, 0)
BLUE = (0, 0, 1)

# Directories
BIN_FOLDER = "bin"
MODELS_FOLDER = "models"
os.makedirs(BIN_FOLDER, exist_ok=True)
os.makedirs(MODELS_FOLDER, exist_ok=True)

# ==========================================
# FILE CONVERTER
# ==========================================
class FileConverter:
    """Converts various 3D/2D formats to GLB"""
    
    SUPPORTED_3D = ['.obj', '.stl', '.ply', '.dae', '.gltf', '.glb', '.fbx', '.3ds']
    SUPPORTED_2D = ['.png', '.jpg', '.jpeg', '.bmp', '.svg']
    
    @staticmethod
    def convert_to_glb(input_path):
        """Convert any supported file to GLB format"""
        ext = Path(input_path).suffix.lower()
        output_path = Path(MODELS_FOLDER) / f"{Path(input_path).stem}.glb"
        
        try:
            if ext in FileConverter.SUPPORTED_3D:
                if ext == '.glb':
                    # Already GLB, just copy
                    import shutil
                    shutil.copy(input_path, output_path)
                else:
                    # Load and convert to GLB
                    mesh = trimesh.load(input_path, force='mesh')
                    mesh.export(str(output_path), file_type='glb')
                    
            elif ext in FileConverter.SUPPORTED_2D:
                # Convert 2D image to 3D plane with texture
                mesh = FileConverter.image_to_3d_plane(input_path)
                mesh.export(str(output_path), file_type='glb')
            else:
                print(f"Unsupported format: {ext}")
                return None
                
            print(f"✓ Converted to: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"✗ Conversion failed: {e}")
            return None
    
    @staticmethod
    def image_to_3d_plane(image_path):
        """Convert 2D image to textured 3D plane"""
        from PIL import Image
        
        # Create a simple plane mesh
        vertices = np.array([
            [-1, -1, 0],
            [1, -1, 0],
            [1, 1, 0],
            [-1, 1, 0]
        ])
        
        faces = np.array([
            [0, 1, 2],
            [0, 2, 3]
        ])
        
        # UV coordinates for texture mapping
        uv = np.array([
            [0, 0],
            [1, 0],
            [1, 1],
            [0, 1]
        ])
        
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        
        # Load and attach texture
        img = Image.open(image_path)
        material = trimesh.visual.material.SimpleMaterial(image=img)
        mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=material)
        
        return mesh

# ==========================================
# MESH ANALYZER
# ==========================================
class MeshAnalyzer:
    """Analyzes mesh structure and provides detailed info"""
    
    @staticmethod
    def analyze(glb_path):
        """Extract detailed mesh information"""
        try:
            mesh = trimesh.load(glb_path, force='mesh')
            
            info = {
                'vertices': len(mesh.vertices),
                'faces': len(mesh.faces),
                'edges': len(mesh.edges),
                'bounds': mesh.bounds.tolist(),
                'center': mesh.centroid.tolist(),
                'volume': float(mesh.volume) if mesh.is_volume else 0,
                'area': float(mesh.area),
                'is_watertight': mesh.is_watertight,
                'is_convex': mesh.is_convex,
            }
            
            return mesh, info
        except Exception as e:
            print(f"Analysis failed: {e}")
            return None, None

# ==========================================
# HAND GESTURE DETECTOR
# ==========================================
class HandGestureDetector:
    """Advanced hand gesture recognition"""
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None
        
    def find_hands(self, img):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)
        return self.results.multi_hand_landmarks
    
    def get_gesture(self, img_width, img_height):
        """Detect various gestures with improved accuracy"""
        if not self.results or not self.results.multi_hand_landmarks:
            return None, {}
        
        hand_lms = self.results.multi_hand_landmarks[0]
        landmarks = hand_lms.landmark
        
        # Get key points
        thumb_tip = landmarks[4]
        thumb_ip = landmarks[3]
        index_tip = landmarks[8]
        index_pip = landmarks[6]
        index_mcp = landmarks[5]
        middle_tip = landmarks[12]
        middle_pip = landmarks[10]
        ring_tip = landmarks[16]
        ring_pip = landmarks[14]
        pinky_tip = landmarks[20]
        pinky_pip = landmarks[18]
        wrist = landmarks[0]
        palm_base = landmarks[9]
        
        # Convert to pixel coordinates
        def to_pixel(lm):
            return int(lm.x * img_width), int(lm.y * img_height)
        
        def distance(lm1, lm2):
            p1 = to_pixel(lm1)
            p2 = to_pixel(lm2)
            return math.hypot(p1[0] - p2[0], p1[1] - p2[1])
        
        thumb_pos = to_pixel(thumb_tip)
        index_pos = to_pixel(index_tip)
        middle_pos = to_pixel(middle_tip)
        palm_pos = to_pixel(palm_base)
        wrist_pos = to_pixel(wrist)
        
        # Calculate distances
        thumb_index_dist = distance(thumb_tip, index_tip)
        
        # Check if fingers are extended
        def is_finger_extended(tip, pip):
            return tip.y < pip.y - 0.02
        
        index_extended = is_finger_extended(index_tip, index_pip)
        middle_extended = is_finger_extended(middle_tip, middle_pip)
        ring_extended = is_finger_extended(ring_tip, ring_pip)
        pinky_extended = is_finger_extended(pinky_tip, pinky_pip)
        
        # Gesture: PINCH (thumb + index close) - for ZOOM
        if thumb_index_dist < 60:
            center_x = (thumb_pos[0] + index_pos[0]) // 2
            center_y = (thumb_pos[1] + index_pos[1]) // 2
            # Scale based on distance (15-60 pixels)
            scale_factor = max(0, (thumb_index_dist - 15) / 45.0)
            return "PINCH", {"x": center_x, "y": center_y, "distance": thumb_index_dist, "scale": scale_factor}
        
        # Gesture: GRAB (fist - all fingers closed) - for ROTATE
        all_fingers_closed = not any([index_extended, middle_extended, ring_extended, pinky_extended])
        if all_fingers_closed:
            return "GRAB", {"x": palm_pos[0], "y": palm_pos[1]}
        
        # Gesture: OPEN PALM (all fingers extended) - for RESET
        all_fingers_extended = all([index_extended, middle_extended, ring_extended, pinky_extended])
        if all_fingers_extended and thumb_index_dist > 100:
            return "OPEN_PALM", {"x": palm_pos[0], "y": palm_pos[1]}
        
        # Gesture: POINT (only index extended) - for SELECT/DELETE
        if index_extended and not middle_extended and not ring_extended:
            return "POINT", {"x": index_pos[0], "y": index_pos[1]}
        
        # Default: MOVE (2-3 fingers extended)
        return "MOVE", {"x": index_pos[0], "y": index_pos[1]}

# ==========================================
# 3D MODEL RENDERER
# ==========================================
class Model3D:
    """Handles 3D model rendering"""
    
    def __init__(self, glb_path):
        self.path = glb_path
        self.position = [0, 0, -5]
        self.base_position = [0, 0, -5]  # Store original grid position
        self.rotation = [0, 0, 0]
        self.scale = 1.0
        self.display_list = None
        self.scene = None
        self.geometries = []
        
        # Load as scene to preserve individual geometries and materials
        try:
            loaded = trimesh.load(glb_path, force='scene')
            if isinstance(loaded, trimesh.Scene):
                self.scene = loaded
                # Store each geometry separately with its materials
                for name, geom in loaded.geometry.items():
                    self.geometries.append(geom)
                    print(f"  Geometry '{name}': {len(geom.faces)} faces")
                    # Debug: check what visual data is available
                    if hasattr(geom, 'visual'):
                        print(f"    Visual type: {type(geom.visual).__name__}")
                        if hasattr(geom.visual, 'face_colors'):
                            print(f"    Has face_colors: {geom.visual.face_colors is not None}")
                        if hasattr(geom.visual, 'vertex_colors'):
                            print(f"    Has vertex_colors: {geom.visual.vertex_colors is not None}")
                        if hasattr(geom.visual, 'main_color'):
                            print(f"    Main color: {geom.visual.main_color}")
                # Also create a merged mesh for bounds calculation
                self.mesh = loaded.to_geometry()
            else:
                self.mesh = loaded
                self.geometries = [loaded]
        except Exception as e:
            print(f"Scene load failed: {e}, trying simple mesh")
            # Fallback to simple mesh loading
            self.mesh = trimesh.load(glb_path, force='mesh')
            self.geometries = [self.mesh]
        
        self.info = self._analyze_mesh()
        
        if self.mesh or self.geometries:
            self.create_display_list()
    
    def _analyze_mesh(self):
        """Quick mesh analysis"""
        try:
            info = {
                'vertices': len(self.mesh.vertices),
                'faces': len(self.mesh.faces),
                'edges': len(self.mesh.edges),
                'bounds': self.mesh.bounds.tolist(),
                'center': self.mesh.centroid.tolist(),
                'volume': float(self.mesh.volume) if self.mesh.is_volume else 0,
                'area': float(self.mesh.area),
                'is_watertight': self.mesh.is_watertight,
                'is_convex': self.mesh.is_convex,
            }
            return info
        except:
            return {}
    
    def create_display_list(self):
        """Create OpenGL display list for efficient rendering"""
        self.display_list = glGenLists(1)
        glNewList(self.display_list, GL_COMPILE)
        
        # Normalize mesh to fit in view
        bounds = self.mesh.bounds
        size = np.max(bounds[1] - bounds[0])
        self.scale_factor = 2.0 / size if size > 0 else 1.0
        
        # Center the mesh
        center = (bounds[0] + bounds[1]) / 2
        
        # Enable lighting for realistic rendering
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_LIGHT1)  # Add second light for better illumination
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Main light (key light from top-right)
        glLightfv(GL_LIGHT0, GL_POSITION, [10, 10, 10, 0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1])
        glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1])
        
        # Fill light (from opposite side for better color visibility)
        glLightfv(GL_LIGHT1, GL_POSITION, [-10, 5, 10, 0])
        glLightfv(GL_LIGHT1, GL_AMBIENT, [0.2, 0.2, 0.2, 1])
        glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.6, 0.6, 0.6, 1])
        glLightfv(GL_LIGHT1, GL_SPECULAR, [0.5, 0.5, 0.5, 1])
        
        # Enable material properties for glossy/metallic look
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 128)  # Higher shininess for metallic look
        
        # Try to get colors from the mesh visual data
        face_colors = None
        vertex_colors = None
        
        # Try to convert visual to ColorVisuals first (this extracts colors from materials)
        if hasattr(self.mesh, 'visual') and hasattr(self.mesh.visual, 'to_color'):
            try:
                color_visual = self.mesh.visual.to_color()
                if hasattr(color_visual, 'face_colors') and color_visual.face_colors is not None:
                    face_colors = color_visual.face_colors
                    print(f"  Using face colors from to_color(): {len(face_colors)} faces")
                elif hasattr(color_visual, 'vertex_colors') and color_visual.vertex_colors is not None:
                    vertex_colors = color_visual.vertex_colors
                    print(f"  Using vertex colors from to_color(): {len(vertex_colors)} vertices")
            except Exception as e:
                print(f"  to_color() failed: {e}")
        
        # Fallback: Check for face colors directly
        if face_colors is None and vertex_colors is None:
            if hasattr(self.mesh.visual, 'face_colors') and self.mesh.visual.face_colors is not None:
                face_colors = self.mesh.visual.face_colors
                print(f"  Using face colors: {len(face_colors)} faces")
            # Check for vertex colors
            elif hasattr(self.mesh.visual, 'vertex_colors') and self.mesh.visual.vertex_colors is not None:
                vertex_colors = self.mesh.visual.vertex_colors
                print(f"  Using vertex colors: {len(vertex_colors)} vertices")
            # Check if it's a ColorVisuals object with main_color
            elif hasattr(self.mesh.visual, 'main_color') and self.mesh.visual.main_color is not None:
                face_colors = np.tile(self.mesh.visual.main_color, (len(self.mesh.faces), 1))
                print(f"  Using main color: {self.mesh.visual.main_color}")
            else:
                print(f"  No color data found, using default colors")
        
        # Draw solid faces with proper colors
        glBegin(GL_TRIANGLES)
        for i, face in enumerate(self.mesh.faces):
            # Get vertices
            v0 = (self.mesh.vertices[face[0]] - center) * self.scale_factor
            v1 = (self.mesh.vertices[face[1]] - center) * self.scale_factor
            v2 = (self.mesh.vertices[face[2]] - center) * self.scale_factor
            
            # Calculate face normal
            edge1 = v1 - v0
            edge2 = v2 - v0
            normal = np.cross(edge1, edge2)
            norm = np.linalg.norm(normal)
            if norm > 0:
                normal = normal / norm
            
            glNormal3fv(normal)
            
            # Apply colors with proper color space handling
            if face_colors is not None:
                # Use face color - ensure proper color range
                color = face_colors[i][:3]
                if color.max() > 1.0:
                    color = color / 255.0
                # Clamp colors to valid range
                color = np.clip(color, 0.0, 1.0)
                glColor3fv(color)
                glVertex3fv(v0)
                glVertex3fv(v1)
                glVertex3fv(v2)
            elif vertex_colors is not None:
                # Use vertex colors - interpolate across face
                for j, vertex_idx in enumerate(face):
                    color = vertex_colors[vertex_idx][:3]
                    if color.max() > 1.0:
                        color = color / 255.0
                    color = np.clip(color, 0.0, 1.0)
                    glColor3fv(color)
                    glVertex3fv([v0, v1, v2][j])
            else:
                # Default: use a nice blue-gray color similar to the car
                glColor3f(0.3, 0.4, 0.6)
                glVertex3fv(v0)
                glVertex3fv(v1)
                glVertex3fv(v2)
        glEnd()
        
        glDisable(GL_LIGHTING)
        glDisable(GL_LIGHT1)
        
        glEndList()
    
    def render(self):
        """Render the 3D model"""
        if not self.display_list:
            return
        
        glPushMatrix()
        glTranslatef(*self.position)
        glRotatef(self.rotation[0], 1, 0, 0)
        glRotatef(self.rotation[1], 0, 1, 0)
        glRotatef(self.rotation[2], 0, 0, 1)
        glScalef(self.scale, self.scale, self.scale)
        
        glCallList(self.display_list)
        
        glPopMatrix()

# ==========================================
# UI ELEMENTS
# ==========================================
class RecycleBin:
    """Recycle bin UI element"""
    
    def __init__(self, x, y, size=100):
        self.x = x
        self.y = y
        self.size = size
        self.hover = False
        self.items = []
    
    def check_hover(self, mx, my):
        """Check if mouse/hand is over bin"""
        self.hover = (self.x <= mx <= self.x + self.size and 
                     self.y <= my <= self.y + self.size)
        return self.hover
    
    def add_item(self, item_path):
        """Move item to bin"""
        import shutil
        bin_path = Path(BIN_FOLDER) / Path(item_path).name
        shutil.move(item_path, bin_path)
        self.items.append(str(bin_path))
        print(f"🗑️ Moved to bin: {Path(item_path).name}")
    
    def render_2d(self):
        """Render bin icon in 2D overlay"""
        # Switch to 2D orthographic projection
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, WINDOW_WIDTH, WINDOW_HEIGHT, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        
        # Draw bin background with glow effect
        if self.hover:
            # Outer glow
            glColor4f(1.0, 0.2, 0.2, 0.3)
            glBegin(GL_QUADS)
            glVertex2f(self.x - 5, self.y - 5)
            glVertex2f(self.x + self.size + 5, self.y - 5)
            glVertex2f(self.x + self.size + 5, self.y + self.size + 5)
            glVertex2f(self.x - 5, self.y + self.size + 5)
            glEnd()
            color = (0.9, 0.1, 0.1)
        else:
            color = (0.2, 0.2, 0.2)
        
        # Main bin background
        glColor3f(*color)
        glBegin(GL_QUADS)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + self.size, self.y)
        glVertex2f(self.x + self.size, self.y + self.size)
        glVertex2f(self.x, self.y + self.size)
        glEnd()
        
        # Draw border
        glColor3f(0.0, 1.0, 1.0)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + self.size, self.y)
        glVertex2f(self.x + self.size, self.y + self.size)
        glVertex2f(self.x, self.y + self.size)
        glEnd()
        
        # Draw bin icon (trash can)
        glColor3f(1, 1, 1)
        glLineWidth(4)
        cx, cy = self.x + self.size // 2, self.y + self.size // 2
        
        # Bin body
        glBegin(GL_LINE_LOOP)
        glVertex2f(cx - 25, cy - 15)
        glVertex2f(cx + 25, cy - 15)
        glVertex2f(cx + 20, cy + 25)
        glVertex2f(cx - 20, cy + 25)
        glEnd()
        
        # Bin lid
        glBegin(GL_LINES)
        glVertex2f(cx - 30, cy - 15)
        glVertex2f(cx + 30, cy - 15)
        glVertex2f(cx - 5, cy - 25)
        glVertex2f(cx + 5, cy - 25)
        glVertex2f(cx - 5, cy - 25)
        glVertex2f(cx - 5, cy - 15)
        glVertex2f(cx + 5, cy - 25)
        glVertex2f(cx + 5, cy - 15)
        glEnd()
        
        glEnable(GL_DEPTH_TEST)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

# ==========================================
# MAIN APPLICATION
# ==========================================
class JarvisAR:
    def __init__(self):
        pygame.init()
        self.display = (WINDOW_WIDTH, WINDOW_HEIGHT)
        pygame.display.set_mode(self.display, DOUBLEBUF | OPENGL)
        pygame.display.set_caption("🤖 Jarvis AR - 3D Model Processor")
        
        # Camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, CAP_WIDTH)
        self.cap.set(4, CAP_HEIGHT)
        
        # Hand detector
        self.detector = HandGestureDetector()
        
        # OpenGL setup
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        gluPerspective(45, (WINDOW_WIDTH / WINDOW_HEIGHT), 0.1, 50.0)
        
        # Models
        self.models = []
        self.active_model_idx = 0
        
        # UI
        self.recycle_bin = RecycleBin(WINDOW_WIDTH - 100, 20)
        
        # State
        self.clock = pygame.time.Clock()
        self.running = True
        self.last_gesture = None
        self.gesture_data = {}
        self.current_gesture_display = ""
        self.delete_cooldown = 0
        
        # Smooth movement
        self.target_x, self.target_y = 0, 0
        self.cur_x, self.cur_y = 0, 0
        
        # Font for UI (pygame font)
        pygame.font.init()
        self.font = pygame.font.SysFont('Arial', 24, bold=True)
        self.small_font = pygame.font.SysFont('Arial', 18)
        
    def load_files(self):
        """Open file dialog and load multiple 3D/2D files"""
        root = Tk()
        root.withdraw()
        file_paths = filedialog.askopenfilenames(
            title="Select 3D or 2D files (multiple selection allowed)",
            filetypes=[
                ("All Supported", "*.obj *.stl *.ply *.glb *.gltf *.png *.jpg"),
                ("3D Models", "*.obj *.stl *.ply *.glb *.gltf"),
                ("Images", "*.png *.jpg *.jpeg *.bmp"),
                ("All Files", "*.*")
            ]
        )
        root.destroy()
        
        if file_paths:
            # Arrange models in a grid layout
            num_models = len(file_paths)
            grid_size = int(np.ceil(np.sqrt(num_models)))
            spacing = 3.0
            
            for idx, file_path in enumerate(file_paths):
                print(f"📂 Loading: {file_path}")
                glb_path = FileConverter.convert_to_glb(file_path)
                if glb_path:
                    model = Model3D(glb_path)
                    if model.mesh:
                        # Position models in a grid
                        row = idx // grid_size
                        col = idx % grid_size
                        offset_x = (col - grid_size / 2 + 0.5) * spacing
                        offset_y = (row - grid_size / 2 + 0.5) * spacing
                        model.position = [offset_x, offset_y, -8]
                        model.base_position = [offset_x, offset_y, -8]  # Store base position
                        model.scale = 0.8  # Smaller scale for multiple models
                        
                        self.models.append(model)
                        print(f"✓ Loaded model {idx + 1}/{num_models} with {model.info['vertices']} vertices")
            
            if self.models:
                self.active_model_idx = len(self.models) - 1
                print(f"\n✓ Total models loaded: {len(self.models)}")
    
    def handle_gestures(self, gesture, data):
        """Process hand gestures with improved controls"""
        if not self.models:
            return
        
        model = self.models[self.active_model_idx]
        
        # Map screen coordinates to world coordinates
        norm_x = (data.get('x', CAP_WIDTH // 2) - CAP_WIDTH / 2) / (CAP_WIDTH / 2)
        norm_y = -(data.get('y', CAP_HEIGHT // 2) - CAP_HEIGHT / 2) / (CAP_HEIGHT / 2)
        self.target_x = norm_x * 3.5
        self.target_y = norm_y * 2.5
        
        if gesture == "PINCH":
            # Zoom with pinch - based on distance between fingers
            distance = data.get('distance', 35)
            # Map distance (20-50) to scale (0.3-3.0)
            target_scale = max(0.3, min(3.0, 0.5 + (distance - 20) / 30.0 * 2.5))
            model.scale = target_scale
            self.current_gesture_display = f"PINCH - Zoom: {model.scale:.2f}x"
            
        elif gesture == "GRAB":
            # Rotate with grab - continuous rotation
            model.rotation[0] += 2
            model.rotation[1] += 3
            self.current_gesture_display = "GRAB - Rotating"
            
        elif gesture == "OPEN_PALM":
            # Reset position to base position
            model.position = model.base_position.copy()
            model.rotation = [0, 0, 0]
            model.scale = 0.8 if len(self.models) > 1 else 1.0
            self.current_gesture_display = "OPEN PALM - Reset"
            # Reset gesture offset
            self.cur_x = 0
            self.cur_y = 0
            self.target_x = 0
            self.target_y = 0
            
        elif gesture == "POINT":
            # Map hand position to screen coordinates (flip Y because camera is flipped)
            hand_screen_x = int((data.get('x', CAP_WIDTH // 2) / CAP_WIDTH) * WINDOW_WIDTH)
            hand_screen_y = int((data.get('y', CAP_HEIGHT // 2) / CAP_HEIGHT) * WINDOW_HEIGHT)
            
            # Check if pointing at recycle bin
            if self.recycle_bin.check_hover(hand_screen_x, hand_screen_y):
                # Delete current model (cooldown prevents accidental rapid deletion)
                if len(self.models) > 0 and self.delete_cooldown == 0:
                    deleted_model = self.models.pop(self.active_model_idx)
                    self.recycle_bin.add_item(deleted_model.path)
                    if len(self.models) > 0:
                        self.active_model_idx = min(self.active_model_idx, len(self.models) - 1)
                    else:
                        self.active_model_idx = 0
                    self.delete_cooldown = 60  # 2 second cooldown at 30fps
                    self.current_gesture_display = "🗑️ DELETED!"
                elif self.delete_cooldown > 0:
                    self.current_gesture_display = f"🗑️ Wait... ({self.delete_cooldown // 30}s)"
                else:
                    self.current_gesture_display = "🗑️ Point at Bin - HOVER"
            else:
                self.current_gesture_display = "👆 POINT - Move to Bin to Delete"
        
        elif gesture == "MOVE":
            self.current_gesture_display = "👉 MOVE - Positioning"
    
    def draw_selection_indicator(self, model):
        """Draw a glowing box around the selected model"""
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        
        glPushMatrix()
        glTranslatef(*model.position)
        glRotatef(model.rotation[0], 1, 0, 0)
        glRotatef(model.rotation[1], 0, 1, 0)
        glRotatef(model.rotation[2], 0, 0, 1)
        glScalef(model.scale, model.scale, model.scale)
        
        # Draw wireframe box
        size = 1.5
        glColor4f(0.0, 1.0, 1.0, 0.8)
        glLineWidth(3)
        
        # Draw box edges
        glBegin(GL_LINES)
        # Bottom face
        glVertex3f(-size, -size, -size); glVertex3f(size, -size, -size)
        glVertex3f(size, -size, -size); glVertex3f(size, -size, size)
        glVertex3f(size, -size, size); glVertex3f(-size, -size, size)
        glVertex3f(-size, -size, size); glVertex3f(-size, -size, -size)
        # Top face
        glVertex3f(-size, size, -size); glVertex3f(size, size, -size)
        glVertex3f(size, size, -size); glVertex3f(size, size, size)
        glVertex3f(size, size, size); glVertex3f(-size, size, size)
        glVertex3f(-size, size, size); glVertex3f(-size, size, -size)
        # Vertical edges
        glVertex3f(-size, -size, -size); glVertex3f(-size, size, -size)
        glVertex3f(size, -size, -size); glVertex3f(size, size, -size)
        glVertex3f(size, -size, size); glVertex3f(size, size, size)
        glVertex3f(-size, -size, size); glVertex3f(-size, size, size)
        glEnd()
        
        glPopMatrix()
        glEnable(GL_DEPTH_TEST)
    
    def render_camera_background(self, frame):
        """Render camera feed as background"""
        frame = cv2.flip(frame, 0)
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, CAP_WIDTH, CAP_HEIGHT, 
                     0, GL_RGB, GL_UNSIGNED_BYTE, frame.tobytes())
        
        glDisable(GL_DEPTH_TEST)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glColor3f(1, 1, 1)
        
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(0, 0)
        glTexCoord2f(1, 0); glVertex2f(WINDOW_WIDTH, 0)
        glTexCoord2f(1, 1); glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT)
        glTexCoord2f(0, 1); glVertex2f(0, WINDOW_HEIGHT)
        glEnd()
        
        glDisable(GL_TEXTURE_2D)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glEnable(GL_DEPTH_TEST)
        
        glDeleteTextures([tex_id])
    
    def run(self):
        """Main application loop"""
        print("\n🤖 JARVIS AR - MULTI-MODEL MODE:")
        print("  👆 POINT - Select/Delete (point at bin)")
        print("  🤏 PINCH - Zoom in/out active model")
        print("  ✊ GRAB - Rotate active model")
        print("  ✋ OPEN PALM - Reset active model")
        print("  ⌨️  SPACE - Load multiple files")
        print("  ⌨️  TAB - Switch between models")
        print("  ⌨️  F - Toggle fullscreen")
        print("  ⌨️  ESC - Exit\n")
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.load_files()
                    elif event.key == pygame.K_TAB and self.models:
                        self.active_model_idx = (self.active_model_idx + 1) % len(self.models)
                        print(f"Switched to model {self.active_model_idx + 1}/{len(self.models)}")
                    elif event.key == pygame.K_f:
                        pygame.display.toggle_fullscreen()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
            
            # Read camera
            success, frame = self.cap.read()
            if not success:
                continue
            
            frame = cv2.flip(frame, 1)
            
            # Detect gestures
            self.detector.find_hands(frame)
            gesture, data = self.detector.get_gesture(CAP_WIDTH, CAP_HEIGHT)
            
            if gesture:
                self.handle_gestures(gesture, data)
                self.last_gesture = gesture
                self.gesture_data = data
            
            # Smooth movement
            alpha = 0.15
            self.cur_x += (self.target_x - self.cur_x) * alpha
            self.cur_y += (self.target_y - self.cur_y) * alpha
            
            # Render
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            
            # Background
            self.render_camera_background(frame)
            
            # 3D Models - Render all models
            if self.models:
                for idx, model in enumerate(self.models):
                    # Only update active model's position (relative to base position)
                    if idx == self.active_model_idx:
                        # Apply gesture movement relative to base position
                        model.position[0] = model.base_position[0] + self.cur_x
                        model.position[1] = model.base_position[1] + self.cur_y
                        model.position[2] = model.base_position[2]
                        # Only auto-rotate if not being grabbed
                        if gesture != "GRAB" and gesture != "PINCH":
                            model.rotation[1] += 0.3
                    else:
                        # Keep inactive models at their base position
                        model.position = model.base_position.copy()
                    
                    # Render model
                    model.render()
                    
                    # Draw selection indicator around active model
                    if idx == self.active_model_idx:
                        self.draw_selection_indicator(model)
            
            # UI Overlay (render before text)
            self.recycle_bin.render_2d()
            self.render_ui_overlay()
            
            # Render text on top (after OpenGL rendering)
            self.render_text_overlay()
            
            # Update cooldowns
            if self.delete_cooldown > 0:
                self.delete_cooldown -= 1
            
            pygame.display.flip()
            self.clock.tick(30)
        
        self.cleanup()
    
    def render_ui_overlay(self):
        """Render UI overlay with gesture info and instructions"""
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, WINDOW_WIDTH, WINDOW_HEIGHT, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        
        # Top bar background
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(WINDOW_WIDTH, 0)
        glVertex2f(WINDOW_WIDTH, 60)
        glVertex2f(0, 60)
        glEnd()
        
        # Bottom bar background
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(0, WINDOW_HEIGHT - 80)
        glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT - 80)
        glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT)
        glVertex2f(0, WINDOW_HEIGHT)
        glEnd()
        
        # Current gesture indicator (left side)
        if self.last_gesture:
            glColor4f(0.0, 0.8, 1.0, 0.8)
            glBegin(GL_QUADS)
            glVertex2f(10, 10)
            glVertex2f(300, 10)
            glVertex2f(300, 50)
            glVertex2f(10, 50)
            glEnd()
            
            # Border
            glColor3f(0.0, 1.0, 1.0)
            glLineWidth(2)
            glBegin(GL_LINE_LOOP)
            glVertex2f(10, 10)
            glVertex2f(300, 10)
            glVertex2f(300, 50)
            glVertex2f(10, 50)
            glEnd()
        
        # Model info (right side top)
        if self.models:
            model = self.models[self.active_model_idx]
            glColor4f(0.0, 0.5, 0.6, 0.8)
            glBegin(GL_QUADS)
            glVertex2f(WINDOW_WIDTH - 310, 10)
            glVertex2f(WINDOW_WIDTH - 10, 10)
            glVertex2f(WINDOW_WIDTH - 10, 50)
            glVertex2f(WINDOW_WIDTH - 310, 50)
            glEnd()
            
            glColor3f(0.0, 1.0, 1.0)
            glLineWidth(2)
            glBegin(GL_LINE_LOOP)
            glVertex2f(WINDOW_WIDTH - 310, 10)
            glVertex2f(WINDOW_WIDTH - 10, 10)
            glVertex2f(WINDOW_WIDTH - 10, 50)
            glVertex2f(WINDOW_WIDTH - 310, 50)
            glEnd()
        
        # Instructions panel (bottom)
        glColor4f(0.0, 0.3, 0.4, 0.9)
        glBegin(GL_QUADS)
        glVertex2f(10, WINDOW_HEIGHT - 70)
        glVertex2f(WINDOW_WIDTH - 10, WINDOW_HEIGHT - 70)
        glVertex2f(WINDOW_WIDTH - 10, WINDOW_HEIGHT - 10)
        glVertex2f(10, WINDOW_HEIGHT - 10)
        glEnd()
        
        glColor3f(0.0, 1.0, 1.0)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(10, WINDOW_HEIGHT - 70)
        glVertex2f(WINDOW_WIDTH - 10, WINDOW_HEIGHT - 70)
        glVertex2f(WINDOW_WIDTH - 10, WINDOW_HEIGHT - 10)
        glVertex2f(10, WINDOW_HEIGHT - 10)
        glEnd()
        
        glEnable(GL_DEPTH_TEST)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    
    def render_text_overlay(self):
        """Render text information using OpenGL texture rendering"""
        # Switch to 2D mode
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, WINDOW_WIDTH, WINDOW_HEIGHT, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_TEXTURE_2D)
        
        # Helper function to render text as texture
        def render_text(text, x, y, font, color):
            text_surface = font.render(text, True, color)
            text_data = pygame.image.tostring(text_surface, "RGBA", False)
            
            width = text_surface.get_width()
            height = text_surface.get_height()
            
            tex_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, tex_id)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, text_data)
            
            glColor4f(1, 1, 1, 1)
            glBegin(GL_QUADS)
            glTexCoord2f(0, 0); glVertex2f(x, y)
            glTexCoord2f(1, 0); glVertex2f(x + width, y)
            glTexCoord2f(1, 1); glVertex2f(x + width, y + height)
            glTexCoord2f(0, 1); glVertex2f(x, y + height)
            glEnd()
            
            glDeleteTextures([tex_id])
        
        # Current gesture
        if self.last_gesture:
            render_text(f"{self.current_gesture_display}", 20, 20, self.font, (255, 255, 255))
        
        # Model info
        if self.models:
            model = self.models[self.active_model_idx]
            model_name = Path(model.path).stem
            render_text(f"Model: {model_name} ({self.active_model_idx + 1}/{len(self.models)})", WINDOW_WIDTH - 300, 20, self.font, (255, 255, 255))
            render_text(f"Scale: {model.scale:.2f}x", WINDOW_WIDTH - 300, 50, self.small_font, (200, 200, 200))
        
        # Instructions
        if not self.models:
            render_text("Press SPACE to load multiple 3D models", 20, WINDOW_HEIGHT - 50, self.font, (0, 255, 255))
        else:
            render_text("TAB=Switch | Pinch=Zoom | Fist=Rotate | Palm=Reset | Point=Delete | SPACE=Load More", 20, WINDOW_HEIGHT - 45, self.small_font, (0, 255, 255))
        
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_DEPTH_TEST)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    
    def cleanup(self):
        """Clean up resources"""
        self.cap.release()
        pygame.quit()

# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    print("🚀 Starting Jarvis AR System...")
    app = JarvisAR()
    app.run()
