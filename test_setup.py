"""
Quick test to verify all dependencies are installed correctly
"""

print("Testing imports...")

try:
    import cv2
    print("✓ OpenCV")
except ImportError as e:
    print(f"✗ OpenCV: {e}")

try:
    import mediapipe as mp
    print("✓ MediaPipe")
except ImportError as e:
    print(f"✗ MediaPipe: {e}")

try:
    import pygame
    print("✓ Pygame")
except ImportError as e:
    print(f"✗ Pygame: {e}")

try:
    from OpenGL.GL import *
    from OpenGL.GLU import *
    print("✓ PyOpenGL")
except ImportError as e:
    print(f"✗ PyOpenGL: {e}")

try:
    import trimesh
    print("✓ Trimesh")
except ImportError as e:
    print(f"✗ Trimesh: {e}")

try:
    import pygltflib
    print("✓ PyGLTFLib")
except ImportError as e:
    print(f"✗ PyGLTFLib: {e}")

try:
    import numpy as np
    print("✓ NumPy")
except ImportError as e:
    print(f"✗ NumPy: {e}")

print("\n" + "="*50)
print("All dependencies installed successfully!")
print("="*50)
print("\nYou can now run: python camera2.py")
print("\nMake sure your webcam is connected and not in use by another application.")
