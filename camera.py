import cv2
import mediapipe as mp
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np

# ==========================================
# 1. SETUP & CONFIGURATION
# ==========================================
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
CAP_WIDTH = 640
CAP_HEIGHT = 480

# Colors (R, G, B)
CYAN = (0, 1, 1) 
WHITE = (1, 1, 1)

# ==========================================
# 2. MEDIAPIPE HAND TRACKING CLASS
# ==========================================
class HandDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils

    def find_hands(self, img):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)
        return self.results.multi_hand_landmarks

    def get_position_and_scale(self, img_width, img_height):
        """
        Calculates the center (x,y) between Thumb and Index finger
        and the distance (scale) between them.
        """
        x_pos, y_pos = 0, 0
        scale = 1.0
        found = False

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                # Landmark 4 = Thumb Tip, Landmark 8 = Index Tip
                thumb = hand_lms.landmark[4]
                index = hand_lms.landmark[8]

                # Convert normalized coordinates to pixel coordinates
                t_x, t_y = int(thumb.x * img_width), int(thumb.y * img_height)
                i_x, i_y = int(index.x * img_width), int(index.y * img_height)

                # Calculate Center Point (for movement)
                x_pos = (t_x + i_x) // 2
                y_pos = (t_y + i_y) // 2

                # Calculate Distance (for zoom) using Euclidean distance
                distance = ((t_x - i_x)**2 + (t_y - i_y)**2)**0.5
                
                # Normalize scale (heuristic value roughly 20px to 200px)
                scale = distance / 100.0 
                if scale < 0.2: scale = 0.2
                
                found = True
                break # Only track one hand

        return found, x_pos, y_pos, scale

# ==========================================
# 3. OPENGL RENDERING HELPERS
# ==========================================
def draw_cube():
    """ Draws a wireframe cube """
    vertices = (
        (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, -1),
        (1, -1, 1), (1, 1, 1), (-1, -1, 1), (-1, 1, 1)
    )
    edges = (
        (0,1), (0,3), (0,4), (2,1), (2,3), (2,7), 
        (6,3), (6,4), (6,7), (5,1), (5,4), (5,7)
    )
    
    glBegin(GL_LINES)
    glColor3f(0.0, 1.0, 1.0) # Sci-fi Cyan Color
    for edge in edges:
        for vertex in edge:
            glVertex3fv(vertices[vertex])
    glEnd()

    # Add a transparent inner body for cool effect
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glBegin(GL_QUADS)
    glColor4f(0.0, 0.2, 0.3, 0.3) # Dark semi-transparent fill
    faces = (
        (0,1,2,3), (3,2,7,6), (6,7,5,4),
        (4,5,1,0), (1,5,7,2), (4,0,3,6)
    )
    for face in faces:
        for vertex in face:
            glVertex3fv(vertices[vertex])
    glEnd()
    glDisable(GL_BLEND)

def load_camera_texture(frame):
    """ Converts OpenCV image to OpenGL texture """
    # Flip for OpenGL (bottom-left origin)
    frame = cv2.flip(frame, 0) 
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame_data = frame.tobytes()
    
    width, height = frame.shape[1], frame.shape[0]
    
    # Create Texture
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, GL_RGB, GL_UNSIGNED_BYTE, frame_data)
    return tex_id

def draw_background(tex_id, width, height):
    """ Draws the webcam feed as a background quad """
    glDisable(GL_DEPTH_TEST) # Disable depth so background is always behind
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, width, 0, height, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glColor3f(1, 1, 1) # Reset color to white so texture displays correctly
    
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(0, 0)
    glTexCoord2f(1, 0); glVertex2f(width, 0)
    glTexCoord2f(1, 1); glVertex2f(width, height)
    glTexCoord2f(0, 1); glVertex2f(0, height)
    glEnd()
    
    glDisable(GL_TEXTURE_2D)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST) # Re-enable depth for 3D objects
    
    # Cleanup texture to prevent memory leak
    glDeleteTextures([tex_id])

# ==========================================
# 4. MAIN LOOP
# ==========================================
def main():
    # Initialize Pygame
    pygame.init()
    display = (WINDOW_WIDTH, WINDOW_HEIGHT)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Jarvis AR Interface")

    # Initialize Camera
    cap = cv2.VideoCapture(0)
    cap.set(3, CAP_WIDTH)
    cap.set(4, CAP_HEIGHT)

    # Initialize Hand Detector
    detector = HandDetector()

    # OpenGL Setup
    gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
    glTranslatef(0.0, 0.0, -5) # Move camera back to see the object

    # Object State
    cube_rot_x = 0
    cube_rot_y = 0
    
    # Smooth movement variables
    target_x, target_y = 0, 0
    cur_x, cur_y = 0, 0
    target_scale = 1.0
    cur_scale = 1.0
    
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        # 1. READ CAMERA
        success, frame = cap.read()
        if not success:
            continue
            
        frame = cv2.flip(frame, 1) # Mirror view for intuitiveness
        
        # 2. DETECT HANDS
        detector.find_hands(frame)
        found, hx, hy, scale = detector.get_position_and_scale(CAP_WIDTH, CAP_HEIGHT)

        # 3. MAP COORDINATES (2D Image -> 3D World)
        # Map 0-640 (screen) to approx -2.5 to 2.5 (OpenGL world at z=-5)
        # These values depend on the aspect ratio and FOV
        if found:
            # Normalize to -1 to 1
            norm_x = (hx - CAP_WIDTH / 2) / (CAP_WIDTH / 2)
            norm_y = -(hy - CAP_HEIGHT / 2) / (CAP_HEIGHT / 2) # Flip Y
            
            # Scale to World Coordinates (approximate for Z=-5)
            target_x = norm_x * 3.5 
            target_y = norm_y * 2.5
            target_scale = scale
        
        # 4. SMOOTH INTERPOLATION (Easing)
        alpha = 0.2 # Speed of smoothing (0.1 slow, 1.0 instant)
        cur_x += (target_x - cur_x) * alpha
        cur_y += (target_y - cur_y) * alpha
        cur_scale += (target_scale - cur_scale) * alpha

        # 5. RENDER
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # A. Draw Background (Webcam)
        tex_id = load_camera_texture(frame)
        draw_background(tex_id, WINDOW_WIDTH, WINDOW_HEIGHT)

        # B. Draw 3D Object
        glPushMatrix()
        
        # Apply Hand Transformations
        glTranslatef(cur_x, cur_y, -5) # Position
        glScalef(cur_scale, cur_scale, cur_scale) # Zoom
        
        # Auto Rotation (Jarvis style)
        glRotatef(cube_rot_x, 1, 0, 0)
        glRotatef(cube_rot_y, 0, 1, 0)
        cube_rot_x += 1
        cube_rot_y += 1
        
        draw_cube()
        
        glPopMatrix()

        pygame.display.flip()
        clock.tick(30)

    cap.release()

if __name__ == "__main__":
    main()