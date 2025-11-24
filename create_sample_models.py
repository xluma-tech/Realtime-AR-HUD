"""
Creates sample 3D models for testing the Jarvis AR system
"""

import trimesh
import numpy as np
from pathlib import Path

# Create models directory
Path("models").mkdir(exist_ok=True)
Path("sample_models").mkdir(exist_ok=True)

print("Creating sample 3D models...\n")

# 1. Cube
cube = trimesh.creation.box(extents=[2, 2, 2])
cube.export("sample_models/cube.glb")
print("✓ Created: cube.glb")

# 2. Sphere
sphere = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
sphere.export("sample_models/sphere.glb")
print("✓ Created: sphere.glb")

# 3. Cylinder
cylinder = trimesh.creation.cylinder(radius=0.5, height=2.0)
cylinder.export("sample_models/cylinder.glb")
print("✓ Created: cylinder.glb")

# 4. Torus
torus = trimesh.creation.torus(major_radius=1.0, minor_radius=0.3)
torus.export("sample_models/torus.glb")
print("✓ Created: torus.glb")

# 5. Cone
cone = trimesh.creation.cone(radius=1.0, height=2.0)
cone.export("sample_models/cone.glb")
print("✓ Created: cone.glb")

# 6. Capsule
capsule = trimesh.creation.capsule(radius=0.5, height=2.0)
capsule.export("sample_models/capsule.glb")
print("✓ Created: capsule.glb")

# 7. Complex shape - Teapot-like
vertices = []
faces = []
for i in range(20):
    angle = 2 * np.pi * i / 20
    for j in range(10):
        height = j / 10 * 2 - 1
        radius = 0.5 + 0.3 * np.sin(j * np.pi / 10)
        x = radius * np.cos(angle)
        y = height
        z = radius * np.sin(angle)
        vertices.append([x, y, z])

vertices = np.array(vertices)
# Create faces by connecting vertices
for i in range(19):
    for j in range(9):
        v1 = i * 10 + j
        v2 = i * 10 + j + 1
        v3 = (i + 1) * 10 + j
        v4 = (i + 1) * 10 + j + 1
        faces.append([v1, v2, v3])
        faces.append([v2, v4, v3])

faces = np.array(faces)
complex_mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
complex_mesh.export("sample_models/vase.glb")
print("✓ Created: vase.glb")

print("\n" + "="*50)
print("Sample models created in 'sample_models/' folder")
print("="*50)
print("\nYou can now load these models in the Jarvis AR app!")
print("Press SPACE in the app to open the file dialog.")
