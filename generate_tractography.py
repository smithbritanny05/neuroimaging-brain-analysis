"""
White Matter Tractography - DTI Fiber Tracking
3D Slicer diffusion tensor imaging analysis.
Author: Brittany Smith
"""
import math

nx, ny, nz = 55, 55, 45
spacing = 1.0
origin = (-27, -27, -22)

# Brain geometry
brain_center = (0, 0, 5)
brain_radii = (25, 27, 22)

def get_fiber_orientation(x, y, z):
    """Calculate principal diffusion direction for major tracts."""
    
    br = math.sqrt(((x-brain_center[0])/brain_radii[0])**2 + 
                   ((y-brain_center[1])/brain_radii[1])**2 + 
                   ((z-brain_center[2])/brain_radii[2])**2)
    
    if br > 0.95 or br < 0.15:
        return 0, (0,0,0), 0, 0, 0, 0
    
    # Default white matter properties
    fa = 0.3  # Fractional anisotropy
    md = 0.8  # Mean diffusivity (×10⁻³ mm²/s)
    tract_label = 0
    
    # Corpus callosum (connects hemispheres, left-right fibers)
    if abs(z - 12) < 4 and abs(y + 5) < 8 and abs(x) < 20:
        tract_label = 1  # Corpus callosum
        fa = 0.75
        md = 0.7
        # Left-right direction
        direction = (1, 0, 0)
        
    # Corticospinal tract (motor, superior-inferior)
    elif abs(x) < 6 and -15 < y < 5 and -10 < z < 20:
        dist_from_axis = math.sqrt(x**2 + (y+5)**2)
        if dist_from_axis < 8:
            tract_label = 2  # CST
            fa = 0.65
            md = 0.7
            # Superior-inferior direction
            direction = (0, 0, 1)
        else:
            direction = (0, 0, 0)
            
    # Arcuate fasciculus (language, anterior-posterior curve)
    elif 5 < abs(x) < 20 and -5 < y < 15 and 5 < z < 18:
        # Curved path
        angle = math.atan2(z - 10, y - 5)
        tract_label = 3  # Arcuate
        fa = 0.55
        md = 0.75
        direction = (0, math.cos(angle), math.sin(angle))
        
    # Cingulum (limbic, curves around corpus callosum)
    elif abs(x) < 8 and abs(y - 5) < 5 and 10 < z < 20:
        tract_label = 4  # Cingulum
        fa = 0.50
        md = 0.8
        direction = (0, 1, 0)
        
    # Superior longitudinal fasciculus
    elif 8 < abs(x) < 22 and -10 < y < 10 and 10 < z < 18:
        tract_label = 5  # SLF
        fa = 0.45
        md = 0.8
        direction = (0, 1, 0)
        
    # Optic radiation
    elif 10 < abs(x) < 25 and -20 < y < -5 and 0 < z < 12:
        tract_label = 6  # Optic radiation
        fa = 0.50
        md = 0.75
        direction = (0.3, -0.9, 0.1)
        
    else:
        # General white matter (random low anisotropy)
        if 0.3 < br < 0.85:
            fa = 0.25 + 0.1 * math.sin(x + y + z)
            md = 0.85
            direction = (0.5, 0.5, 0.5)
        else:
            direction = (0, 0, 0)
    
    # Normalize direction
    mag = math.sqrt(sum(d**2 for d in direction))
    if mag > 0:
        direction = tuple(d/mag for d in direction)
    
    # Color coding (standard DTI: R=L-R, G=A-P, B=S-I)
    if mag > 0:
        color_r = abs(direction[0])
        color_g = abs(direction[1])
        color_b = abs(direction[2])
    else:
        color_r = color_g = color_b = 0
    
    return tract_label, direction, fa, md, color_r, color_g

tract_labels = []
fa_values = []
md_values = []
direction_x = []
direction_y = []
direction_z = []
color_fa = []

for k in range(nz):
    z = origin[2] + k * spacing
    for j in range(ny):
        y = origin[1] + j * spacing
        for i in range(nx):
            x = origin[0] + i * spacing
            
            tl, dir, fa, md, cr, cg = get_fiber_orientation(x, y, z)
            tract_labels.append(tl)
            fa_values.append(fa)
            md_values.append(md)
            direction_x.append(dir[0] if fa > 0.2 else 0)
            direction_y.append(dir[1] if fa > 0.2 else 0)
            direction_z.append(dir[2] if fa > 0.2 else 0)
            # FA-weighted color
            color_fa.append(fa * (cr + cg + (1-cr-cg)) / 3)

with open("tractography_dti.vtk", "w") as f:
    f.write("# vtk DataFile Version 2.0\nWhite Matter Tractography\nASCII\n")
    f.write(f"DATASET STRUCTURED_POINTS\nDIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {origin[0]} {origin[1]} {origin[2]}\n")
    f.write(f"SPACING {spacing} {spacing} {spacing}\n")
    f.write(f"POINT_DATA {nx*ny*nz}\n")
    
    f.write("SCALARS tract_label float\nLOOKUP_TABLE default\n")
    for v in tract_labels:
        f.write(f"{v}\n")
    
    f.write("SCALARS fractional_anisotropy float\nLOOKUP_TABLE default\n")
    for v in fa_values:
        f.write(f"{v:.3f}\n")
    
    f.write("SCALARS mean_diffusivity float\nLOOKUP_TABLE default\n")
    for v in md_values:
        f.write(f"{v:.3f}\n")
    
    f.write("VECTORS principal_direction float\n")
    for dx, dy, dz in zip(direction_x, direction_y, direction_z):
        f.write(f"{dx:.3f} {dy:.3f} {dz:.3f}\n")
    
    f.write("SCALARS FA_color float\nLOOKUP_TABLE default\n")
    for v in color_fa:
        f.write(f"{v:.3f}\n")

print("Generated: tractography_dti.vtk")
print(f"Grid: {nx}x{ny}x{nz} = {nx*ny*nz} points")
print("Tracts: 1=CC, 2=CST, 3=Arcuate, 4=Cingulum, 5=SLF, 6=Optic")
