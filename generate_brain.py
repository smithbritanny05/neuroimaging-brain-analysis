"""
Brain MRI Segmentation - Multi-Structure Analysis
3D Slicer automated segmentation workflow.
Author: Brittany Smith
Medical Imaging Specialist
"""
import math

# Brain MRI parameters (256x256x180 typical resolution)
nx, ny, nz = 65, 65, 50
spacing = 1.0  # 1mm isotropic
origin = (-32, -32, -25)

# Brain geometry (simplified ellipsoid model)
brain_center = (0, 0, 5)
brain_radii = (28, 32, 25)  # AP, LR, SI dimensions

def distance_from_center(x, y, z, cx, cy, cz):
    return math.sqrt((x-cx)**2 + (y-cy)**2 + (z-cz)**2)

def normalized_brain_position(x, y, z):
    """Normalized position within brain (0=center, 1=surface)."""
    dx = (x - brain_center[0]) / brain_radii[0]
    dy = (y - brain_center[1]) / brain_radii[1]
    dz = (z - brain_center[2]) / brain_radii[2]
    return math.sqrt(dx**2 + dy**2 + dz**2)

def get_brain_structure(x, y, z):
    """Segment brain into anatomical structures."""
    r = normalized_brain_position(x, y, z)
    
    if r > 1.0:
        return 0, 0, 0, 0, 0  # Outside brain
    
    # Tissue classification
    # Gray matter (cortex) - outer layer
    if r > 0.85:
        tissue = 1  # Gray matter
        t1_signal = 800 + 100 * (1 - r) * 5
        t2_signal = 90 + 20 * r
    # White matter - inner
    elif r > 0.3:
        tissue = 2  # White matter
        t1_signal = 600 + 50 * r
        t2_signal = 70 + 10 * r
    # Deep gray (basal ganglia, thalamus)
    else:
        tissue = 3  # Deep gray matter
        t1_signal = 750
        t2_signal = 85
    
    # Ventricles (CSF-filled cavities)
    # Lateral ventricles
    vent_left = distance_from_center(x, y, z, -8, 0, 8)
    vent_right = distance_from_center(x, y, z, 8, 0, 8)
    if vent_left < 6 or vent_right < 6:
        if abs(z - 8) < 10 and abs(y) < 15:
            tissue = 4  # CSF
            t1_signal = 2500
            t2_signal = 500
    
    # Third ventricle
    if abs(x) < 2 and abs(y) < 3 and 0 < z < 15:
        tissue = 4
        t1_signal = 2500
        t2_signal = 500
    
    # Cerebellum (posterior inferior)
    if z < -5 and y < -10 and r < 1.0:
        tissue = 5  # Cerebellum
        t1_signal = 820
        t2_signal = 88
    
    # Brain stem
    if z < 0 and abs(x) < 8 and -20 < y < -5:
        if distance_from_center(x, y, z, 0, -12, -10) < 10:
            tissue = 6  # Brain stem
            t1_signal = 700
            t2_signal = 75
    
    # Probability maps (for segmentation confidence)
    gm_prob = max(0, 1 - abs(r - 0.9) * 5) if tissue == 1 else 0
    wm_prob = max(0, 1 - abs(r - 0.6) * 3) if tissue == 2 else 0
    csf_prob = 1.0 if tissue == 4 else 0
    
    return tissue, t1_signal, t2_signal, gm_prob, wm_prob

tissue_labels = []
t1_intensity = []
t2_intensity = []
gm_probability = []
wm_probability = []

for k in range(nz):
    z = origin[2] + k * spacing
    for j in range(ny):
        y = origin[1] + j * spacing
        for i in range(nx):
            x = origin[0] + i * spacing
            
            tissue, t1, t2, gm, wm = get_brain_structure(x, y, z)
            tissue_labels.append(tissue)
            t1_intensity.append(t1)
            t2_intensity.append(t2)
            gm_probability.append(gm)
            wm_probability.append(wm)

with open("brain_segmentation.vtk", "w") as f:
    f.write("# vtk DataFile Version 2.0\nBrain MRI Segmentation\nASCII\n")
    f.write(f"DATASET STRUCTURED_POINTS\nDIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {origin[0]} {origin[1]} {origin[2]}\n")
    f.write(f"SPACING {spacing} {spacing} {spacing}\n")
    f.write(f"POINT_DATA {nx*ny*nz}\n")
    
    f.write("SCALARS tissue_label float\nLOOKUP_TABLE default\n")
    for v in tissue_labels:
        f.write(f"{v}\n")
    
    f.write("SCALARS T1_intensity float\nLOOKUP_TABLE default\n")
    for v in t1_intensity:
        f.write(f"{v:.1f}\n")
    
    f.write("SCALARS T2_intensity float\nLOOKUP_TABLE default\n")
    for v in t2_intensity:
        f.write(f"{v:.1f}\n")
    
    f.write("SCALARS gray_matter_probability float\nLOOKUP_TABLE default\n")
    for v in gm_probability:
        f.write(f"{v:.3f}\n")
    
    f.write("SCALARS white_matter_probability float\nLOOKUP_TABLE default\n")
    for v in wm_probability:
        f.write(f"{v:.3f}\n")

print("Generated: brain_segmentation.vtk")
print(f"Grid: {nx}x{ny}x{nz} = {nx*ny*nz} points")
print("Labels: 0=background, 1=GM, 2=WM, 3=deep GM, 4=CSF, 5=cerebellum, 6=brainstem")
