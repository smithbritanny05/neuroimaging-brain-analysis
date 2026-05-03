"""
Cortical Surface Mapping - FreeSurfer Style Analysis
3D Slicer cortical thickness and functional mapping.
Author: Brittany Smith
"""
import math

nx, ny, nz = 60, 60, 50
spacing = 1.0
origin = (-30, -30, -25)

brain_center = (0, 0, 5)
brain_radii = (28, 30, 24)

def get_cortical_properties(x, y, z):
    """Calculate cortical surface properties."""
    
    # Normalized brain position
    dx = (x - brain_center[0]) / brain_radii[0]
    dy = (y - brain_center[1]) / brain_radii[1]
    dz = (z - brain_center[2]) / brain_radii[2]
    r = math.sqrt(dx**2 + dy**2 + dz**2)
    
    # Only process cortical ribbon (outer 15%)
    if r < 0.82 or r > 1.0:
        return 0, 0, 0, 0, 0, 0, 0
    
    # Cortical mask
    cortex = 1
    
    # Cortical thickness (varies by region, 2-4mm typical)
    # Thicker in motor/sensory, thinner in visual
    theta = math.atan2(dy, dx)  # Angle around vertical axis
    phi = math.acos(dz / (r + 0.001))  # Angle from top
    
    # Regional thickness variation
    base_thickness = 2.8
    if -0.5 < theta < 0.5 and phi > 1.2:  # Motor strip (precentral)
        thickness = 4.2
        region = 1  # Primary motor
    elif 0.5 < theta < 1.5 and phi > 1.2:  # Sensory strip (postcentral)
        thickness = 3.8
        region = 2  # Primary sensory
    elif phi < 0.8:  # Superior frontal
        thickness = 3.0
        region = 3  # Prefrontal
    elif dy < -0.5:  # Occipital
        thickness = 2.2
        region = 4  # Visual cortex
    elif abs(dx) > 0.6:  # Temporal
        thickness = 3.2
        region = 5  # Temporal
    else:
        thickness = base_thickness
        region = 0  # Other
    
    # Add some realistic variation
    thickness += 0.3 * math.sin(x * 2 + y * 3) * math.cos(z * 2)
    thickness = max(1.5, min(5.0, thickness))
    
    # Curvature (sulci = negative, gyri = positive)
    curvature = math.sin(x * 0.5) * math.cos(y * 0.4) * math.sin(z * 0.3)
    
    # Sulcal depth (distance from outer surface to fundus)
    sulcal_depth = abs(curvature) * 10  # mm
    
    # Functional activation (simulated fMRI)
    # Motor task activation in motor cortex
    if region == 1:
        activation = 3.5 + 1.5 * math.sin(x * 0.3)  # T-score
    elif region == 2:
        activation = 2.8 + 1.0 * math.cos(y * 0.3)
    elif region == 4:
        activation = 2.0 + 0.5 * math.sin(z * 0.2)  # Visual
    else:
        activation = 0.5 + 0.3 * abs(math.sin(x + y))
    
    # Surface area contribution (for parcellation)
    surface_area = (1 + abs(curvature) * 0.5)  # Relative
    
    return cortex, thickness, curvature, sulcal_depth, region, activation, surface_area

cortex_mask = []
thickness = []
curvature = []
sulcal_depth = []
parcellation = []
fmri_activation = []
surface_area = []

for k in range(nz):
    z = origin[2] + k * spacing
    for j in range(ny):
        y = origin[1] + j * spacing
        for i in range(nx):
            x = origin[0] + i * spacing
            
            cm, th, cv, sd, rg, act, sa = get_cortical_properties(x, y, z)
            cortex_mask.append(cm)
            thickness.append(th)
            curvature.append(cv)
            sulcal_depth.append(sd)
            parcellation.append(rg)
            fmri_activation.append(act)
            surface_area.append(sa)

with open("cortical_mapping.vtk", "w") as f:
    f.write("# vtk DataFile Version 2.0\nCortical Surface Analysis\nASCII\n")
    f.write(f"DATASET STRUCTURED_POINTS\nDIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {origin[0]} {origin[1]} {origin[2]}\n")
    f.write(f"SPACING {spacing} {spacing} {spacing}\n")
    f.write(f"POINT_DATA {nx*ny*nz}\n")
    
    for name, data in [("cortex_mask", cortex_mask), ("cortical_thickness_mm", thickness),
                       ("mean_curvature", curvature), ("sulcal_depth_mm", sulcal_depth),
                       ("parcellation_region", parcellation), ("fMRI_activation_T", fmri_activation),
                       ("surface_area_ratio", surface_area)]:
        f.write(f"SCALARS {name} float\nLOOKUP_TABLE default\n")
        for v in data:
            f.write(f"{v:.3f}\n")

# Statistics
valid_thickness = [t for t, m in zip(thickness, cortex_mask) if m > 0]
avg_thickness = sum(valid_thickness) / len(valid_thickness) if valid_thickness else 0

with open("cortical_statistics.txt", "w") as f:
    f.write("CORTICAL SURFACE STATISTICS\n")
    f.write("============================\n\n")
    f.write("Thickness Analysis:\n")
    f.write(f"  Mean Cortical Thickness: {avg_thickness:.2f} mm\n")
    f.write(f"  Range: {min(valid_thickness):.2f} - {max(valid_thickness):.2f} mm\n\n")
    f.write("Regional Parcellation:\n")
    f.write("  0: Other cortical areas\n")
    f.write("  1: Primary Motor Cortex (M1)\n")
    f.write("  2: Primary Sensory Cortex (S1)\n")
    f.write("  3: Prefrontal Cortex\n")
    f.write("  4: Visual Cortex (V1)\n")
    f.write("  5: Temporal Cortex\n\n")
    f.write("fMRI Analysis:\n")
    f.write("  Task: Motor (finger tapping)\n")
    f.write("  Peak Activation: Motor cortex (T > 3.5)\n")
    f.write("  Secondary: Sensory cortex (T > 2.5)\n")

print("Generated: cortical_mapping.vtk")
print("Generated: cortical_statistics.txt")
print(f"Mean cortical thickness: {avg_thickness:.2f} mm")
