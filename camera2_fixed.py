import cv2
import mediapipe as mp
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import trimesh
import os
from pathlib import Path
from tkinter import Tk, filedialog
import math

# Configuration
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
CAP_WIDTH = 320  # Reduced for performance
CAP_HEIGHT = 240  # Reduced for performance

BIN_FOLDER = "bin"
MODELS_FOLDER = "models"
os.makedirs(BIN_FOLDER, exist_ok=True)
os.makedirs(MODELS_FOLDER, exist_ok=True)

# ==========================================
# FILE CONVERTER
# ==========================================
class FileConverter:
    SUPPORTED_3D = ['.obj', '.stl', '.ply', '.dae', '.gltf', '.glb', '.fbx', '.3ds']
    SUPPORTED_2D = ['.png', '.jpg', '.jpeg', '.bmp']
    
    @staticmethod
    def convert_to_glb(input_path):
        ext = Path(input_path).suffix.lower()
        output_path = Path(MODELS_FOLDER) / f"{Path(input_path).stem}.glb"
        
        try:
            if ext in FileConverter.SUPPORTED_3D:
                if ext == '.glb':
                    import shutil
                    shutil.copy(input_path, output_path)
                else:
                    mesh = trimesh.load(input_path, force='mesh')
                    mesh.export(str(output_path), file_type='glb')
            else:
                print(f"Unsupported format: {ext}")
                return None
            
            print(f"✓ Converted: {output_path}")
            return str(output_path)
        except Exception as e:
            print(f"✗ Error: {e}")
            return None

# ==========================================
# HAND GESTURE DETECTOR
# ==========================================
class HandGestureDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.results = None
        
    def find_hands(self, img):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)
        return self.results.multi_hand_landmarks
    
    def get_gesture(self, img_width, img_height):
        if not self.results or not self.results.multi_hand_landmarks:
            return None, {}
        
        hand_lms = self.results.multi_hand_landmarks[0]
        landmarks = hand_lms.landmark
        
        # Key points
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        index_pip = landmarks[6]
        middle_pip = landmarks[10]
        ring_pip = landmarks[14]
        pinky_pip = landmarks[18]
        wrist = landmarks[0]
        
        def to_pixel(lm):
            return int(lm.x * img_width), int(lm.y * img_height)
        
        def distance(lm1, lm2):
            p1 = to_pixel(lm1)
            p2 = to_pixel(lm2)
            return math.hypot(p1[0] - p2[0], p1[1] - p2[1])
        
        thumb_pos = to_pixel(thumb_tip)
        index_pos = to_pixel(index_tip)
        
        thumb_index_dist = distance(thumb_tip, index_tip)
        
        # Check finger extension
        def is_extended(tip, pip):
            return tip.y < pip.y - 0.03
        
        index_ext = is_extended(index_tip, index_pip)
        middle_ext = is_extended(middle_tip, middle_pip)
        ring_ext = is_extended(ring_tip, ring_pip)
        pinky_ext = is_extended(pinky_tip, pinky_pip)
        
        # PINCH - Zoom
        if thumb_index_dist < 60:
            center_x = (thumb_pos[0] + index_pos[0]) // 2
            center_y = (thumb_pos[1] + index_pos[1]) // 2
            return "PINCH", {"x": center_x, "y": center_y, "distance": thumb_index_dist}
        
        # GRAB - Rotate (all fingers closed)
        if not any([index_ext, middle_ext, ring_ext, pinky_ext]):
            return "GRAB", {"x": index_pos[0], "y": index_pos[1]}
        
        # OPEN PALM - Reset (all fingers extended)
        if all([index_ext, middle_ext, ring_ext, pinky_ext]) and thumb_index_dist > 100:
            return "OPEN_PALM", {"x": index_pos[0], "y": index_pos[1]}
        
        # POINT - Select/Delete (only index extended)
        if index_ext and not middle_ext and not ring_ext:
            return "POINT", {"x": index_pos[0], "y": index_pos[1]}
        
        # MOVE - Default
        return "MOVE", {"x": index_pos[0], "y": index_pos[1]}

# ==========================================
# 3D MODEL
# ==========================================
class Model3D:
    def __init__(self, glb_path):
        self.path = glb_path
        self.mesh = trimesh.load(glb_path, force='mesh')
        self.position = [0, 0, -5]
        self.rotation = [0, 0, 0]
        self.scale = 1.0
        
        # Normalize mesh
        bounds = self.mesh.bounds
        size = np.max(bounds[1] - bounds[0])
        self.scale_factor = 2.0 / size if size > 0 else 1.0
        self.center = (bounds[0] + bounds[1]) / 2
        
        # Get mesh colors if available
        self.has_colors = hasattr(self.mesh.visual, 'vertex_colors')
        if self.has_colors:
            self.colors = self.mesh.visual.vertex_colors / 255.0
        
        # Create display list immediately
        self.create_display_list()
        
        print(f"✓ Loaded: {Path(glb_path).name}")
        print(f"  Vertices: {len(self.mesh.vertices)}, Faces: {len(self.mesh.faces)}")
    
    def create_display_list(self):
        """Create optimized display list"""
        self.display_list = glGenLists(1)
        glNewList(self.display_list, GL_COMPILE)
        
        # Enable lighting
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Light setup
        glLightfv(GL_LIGHT0, GL_POSITION, [2, 2, 2, 0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.4, 0.4, 0.4, 1])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.8, 0.8, 0.8, 1])
        
        # Draw solid faces
        glBegin(GL_TRIANGLES)
        for face in self.mesh.faces:
            v0 = (self.mesh.vertices[face[0]] - self.center) * self.scale_factor
            v1 = (self.mesh.vertices[face[1]] - self.center) * self.scale_factor
            v2 = (self.mesh.vertices[face[2]] - self.center) * self.scale_factor
            
            # Calculate normal
            edge1 = v1 - v0
            edge2 = v2 - v0
            normal = np.cross(edge1, edge2)
            norm = np.linalg.norm(normal)
            if norm > 0:
                normal = normal / norm
            
            glNormal3fv(normal)
            
            # Use vertex colors if available
            for vertex_idx in face:
                if self.has_colors:
                    glColor3fv(self.colors[vertex_idx][:3])
                else:
                    glColor3f(0.5, 0.7, 0.9)
                
                vertex = (self.mesh.vertices[vertex_idx] - self.center) * self.scale_factor
                glVertex3fv(vertex)
        glEnd()
        
        glDisable(GL_LIGHTING)
        
        # Draw wireframe (simplified - only every 3rd edge for performance)
        glLineWidth(1.0)
        glColor3f(0.0, 1.0, 1.0)
        glBegin(GL_LINES)
        for i, edge in enumerate(self.mesh.edges_unique):
            if i % 3 == 0:  # Draw only 1/3 of edges for performance
                v0 = (self.mesh.vertices[edge[0]] - self.center) * self.scale_factor
                v1 = (self.mesh.vertices[edge[1]] - self.center) * self.scale_factor
                glVertex3fv(v0)
                glVertex3fv(v1)
        glEnd()
        
        glEndList()
    
    def render(self):
        if not hasattr(self, 'display_list'):
            self.create_display_list()
        
        glPushMatrix()
        glTranslatef(*self.position)
        glRotatef(self.rotation[0], 1, 0, 0)
        glRotatef(self.rotation[1], 0, 1, 0)
        glRotatef(self.rotation[2], 0, 0, 1)
        glScalef(self.scale, self.scale, self.scale)
        
        glCallList(self.display_list)
        
        glPopMatrix()

# ==========================================
# RECYCLE BIN
# ==========================================
class RecycleBin:
    def __init__(self, x, y, size=120):
        self.x = x
        self.y = y
        self.size = size
        self.hover = False
        self.items = []
    
    def check_hover(self, mx, my):
        self.hover = (self.x <= mx <= self.x + self.size and 
                     self.y <= my <= self.y + self.size)
        return self.hover
    
    def add_item(self, item_path):
        import shutil
        bin_path = Path(BIN_FOLDER) / Path(item_path).name
        try:
            shutil.move(item_path, bin_path)
            self.items.append(str(bin_path))
            print(f"🗑️ Deleted: {Path(item_path).name}")
        except:
            pass
    
    def render_2d(self):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, WINDOW_WIDTH, WINDOW_HEIGHT, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glDisable(GL_DEPTH_TEST)
        
        # Background
        if self.hover:
            glColor4f(0.9, 0.1, 0.1, 0.9)
        else:
            glColor4f(0.2, 0.2, 0.2, 0.8)
        
        glBegin(GL_QUADS)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + self.size, self.y)
        glVertex2f(self.x + self.size, self.y + self.size)
        glVertex2f(self.x, self.y + self.size)
        glEnd()
        
        # Border
        glColor3f(0.0, 1.0, 1.0)
        glLineWidth(3)
        glBegin(GL_LINE_LOOP)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + self.size, self.y)
        glVertex2f(self.x + self.size, self.y + self.size)
        glVertex2f(self.x, self.y + self.size)
        glEnd()
        
        # Trash icon
        glColor3f(1, 1, 1)
        glLineWidth(4)
        cx, cy = self.x + self.size // 2, self.y + self.size // 2
        
        glBegin(GL_LINE_LOOP)
        glVertex2f(cx - 30, cy - 20)
        glVertex2f(cx + 30, cy - 20)
        glVertex2f(cx + 25, cy + 30)
        glVertex2f(cx - 25, cy + 30)
        glEnd()
        
        glBegin(GL_LINES)
        glVertex2f(cx - 35, cy - 20)
        glVertex2f(cx + 35, cy - 20)
        glEnd()
        
        glEnable(GL_DEPTH_TEST)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

# ==========================================
# MAIN APP
# ==========================================
class JarvisAR:
    def __init__(self):
        pygame.init()
        self.display = (WINDOW_WIDTH, WINDOW_HEIGHT)
        pygame.display.set_mode(self.display, DOUBLEBUF | OPENGL)
        pygame.display.set_caption("🤖 Jarvis AR")
        
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAP_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAP_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer for less lag
        
        self.detector = HandGestureDetector()
        
        # OpenGL setup
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        gluPerspective(45, (WINDOW_WIDTH / WINDOW_HEIGHT), 0.1, 50.0)
        
        self.models = []
        self.active_idx = 0
        self.recycle_bin = RecycleBin(WINDOW_WIDTH - 140, 20)
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.gesture = None
        self.gesture_text = ""
        self.delete_cooldown = 0
        
        self.target_x, self.target_y = 0, 0
        self.cur_x, self.cur_y = 0, 0
        
        pygame.font.init()
        self.font = pygame.font.SysFont('Arial', 22, bold=True)
        self.small_font = pygame.font.SysFont('Arial', 16)
    
    def load_file(self):
        root = Tk()
        root.withdraw()
        file_path = filedialog.askopenfilename(
            title="Select 3D Model",
            filetypes=[
                ("3D Models", "*.obj *.stl *.ply *.glb *.gltf"),
                ("All Files", "*.*")
            ]
        )
        root.destroy()
        
        if file_path:
            print(f"📂 Loading: {file_path}")
            glb_path = FileConverter.convert_to_glb(file_path)
            if glb_path:
                try:
                    model = Model3D(glb_path)
                    self.models.append(model)
                    self.active_idx = len(self.models) - 1
                except Exception as e:
                    print(f"✗ Failed to load: {e}")
    
    def handle_gestures(self, gesture, data):
        if not self.models:
            return
        
        model = self.models[self.active_idx]
        
        # Map hand to world coords
        norm_x = (data.get('x', CAP_WIDTH // 2) - CAP_WIDTH / 2) / (CAP_WIDTH / 2)
        norm_y = -(data.get('y', CAP_HEIGHT // 2) - CAP_HEIGHT / 2) / (CAP_HEIGHT / 2)
        self.target_x = norm_x * 3.5
        self.target_y = norm_y * 2.5
        
        if gesture == "PINCH":
            dist = data.get('distance', 35)
            model.scale = max(0.2, min(4.0, 0.3 + (dist / 60.0) * 3.7))
            self.gesture_text = f"🤏 PINCH - Zoom: {model.scale:.2f}x"
            
        elif gesture == "GRAB":
            model.rotation[0] += 2
            model.rotation[1] += 3
            self.gesture_text = "✊ GRAB - Rotating"
            
        elif gesture == "OPEN_PALM":
            model.position = [0, 0, -5]
            model.rotation = [0, 0, 0]
            model.scale = 1.0
            self.gesture_text = "✋ OPEN PALM - Reset"
            
        elif gesture == "POINT":
            # Map to screen coords
            screen_x = int((data.get('x') / CAP_WIDTH) * WINDOW_WIDTH)
            screen_y = int((data.get('y') / CAP_HEIGHT) * WINDOW_HEIGHT)
            
            if self.recycle_bin.check_hover(screen_x, screen_y):
                if self.delete_cooldown == 0 and len(self.models) > 0:
                    deleted = self.models.pop(self.active_idx)
                    self.recycle_bin.add_item(deleted.path)
                    self.active_idx = max(0, len(self.models) - 1)
                    self.delete_cooldown = 30
                    self.gesture_text = "🗑️ DELETED!"
                else:
                    self.gesture_text = "🗑️ HOVER - Release to delete"
            else:
                self.gesture_text = "👆 POINT - Move to bin"
        
        elif gesture == "MOVE":
            self.gesture_text = "👉 MOVE - Positioning"
    
    def render_camera_bg(self, frame):
        # Resize frame to match window aspect ratio
        frame_resized = cv2.resize(frame, (WINDOW_WIDTH, WINDOW_HEIGHT))
        frame_resized = cv2.flip(frame_resized, 0)
        frame_resized = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
        
        # Make sure data is contiguous
        frame_data = np.ascontiguousarray(frame_resized)
        
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, WINDOW_WIDTH, WINDOW_HEIGHT,
                     0, GL_RGB, GL_UNSIGNED_BYTE, frame_data)
        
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
    
    def render_ui(self):
        # Top bar
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, WINDOW_WIDTH, WINDOW_HEIGHT, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glDisable(GL_DEPTH_TEST)
        
        # Top background
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(WINDOW_WIDTH, 0)
        glVertex2f(WINDOW_WIDTH, 50)
        glVertex2f(0, 50)
        glEnd()
        
        # Bottom bar
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(0, WINDOW_HEIGHT - 60)
        glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT - 60)
        glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT)
        glVertex2f(0, WINDOW_HEIGHT)
        glEnd()
        
        glEnable(GL_DEPTH_TEST)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
        # Text
        if self.gesture:
            text = self.font.render(self.gesture_text, True, (0, 255, 255))
            text_data = pygame.image.tostring(text, "RGBA", True)
            glWindowPos2d(20, 20)
            glDrawPixels(text.get_width(), text.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_data)
        
        if self.models:
            model = self.models[self.active_idx]
            name = Path(model.path).stem
            text = self.font.render(f"Model: {name} ({self.active_idx + 1}/{len(self.models)})", True, (0, 255, 255))
            text_data = pygame.image.tostring(text, "RGBA", True)
            glWindowPos2d(WINDOW_WIDTH - 400, 20)
            glDrawPixels(text.get_width(), text.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_data)
        
        if not self.models:
            text = self.font.render("Press SPACE to load a 3D model", True, (0, 255, 255))
        else:
            text = self.small_font.render("🤏Pinch=Zoom | ✊Fist=Rotate | ✋Palm=Reset | 👆Point=Delete | SPACE=Load", True, (0, 255, 255))
        text_data = pygame.image.tostring(text, "RGBA", True)
        glWindowPos2d(20, WINDOW_HEIGHT - 40)
        glDrawPixels(text.get_width(), text.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_data)
    
    def run(self):
        print("\n🤖 JARVIS AR - Ready!")
        print("Press SPACE to load a model\n")
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.load_file()
                    elif event.key == pygame.K_TAB and self.models:
                        self.active_idx = (self.active_idx + 1) % len(self.models)
                    elif event.key == pygame.K_f:
                        pygame.display.toggle_fullscreen()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
            
            success, frame = self.cap.read()
            if not success:
                continue
            
            frame = cv2.flip(frame, 1)
            
            # Always process gestures
            self.detector.find_hands(frame)
            gesture_result = self.detector.get_gesture(CAP_WIDTH, CAP_HEIGHT)
            if gesture_result[0]:
                self.gesture, data = gesture_result
            
            if self.gesture:
                self.handle_gestures(self.gesture, data)
            
            # Smooth movement
            alpha = 0.15
            self.cur_x += (self.target_x - self.cur_x) * alpha
            self.cur_y += (self.target_y - self.cur_y) * alpha
            
            # Render
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            
            self.render_camera_bg(frame)
            
            if self.models:
                model = self.models[self.active_idx]
                model.position[0] = self.cur_x
                model.position[1] = self.cur_y
                if self.gesture not in ["GRAB", "PINCH"]:
                    model.rotation[1] += 0.3
                model.render()
            
            self.recycle_bin.render_2d()
            self.render_ui()
            
            if self.delete_cooldown > 0:
                self.delete_cooldown -= 1
            
            pygame.display.flip()
            self.clock.tick(30)
            
            # Show FPS in console occasionally
            if int(self.clock.get_time()) % 100 == 0:
                fps = self.clock.get_fps()
                if fps < 20:
                    print(f"⚠️ Low FPS: {fps:.1f}")
        
        self.cap.release()
        pygame.quit()

if __name__ == "__main__":
    print("🚀 Starting Jarvis AR...")
    app = JarvisAR()
    app.run()
