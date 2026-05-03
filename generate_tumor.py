"""
Brain Tumor Segmentation - Glioblastoma Analysis
3D Slicer tumor volumetrics and enhancement patterns.
Author: Brittany Smith
"""
import math

nx, ny, nz = 60, 60, 45
spacing = 1.0
origin = (-30, -30, -22)

# Brain and tumor parameters
brain_center = (0, 0, 5)
brain_radii = (28, 28, 22)

# Tumor location (right frontal lobe)
tumor_center = (12, 8, 10)
tumor_radius = 18

def get_tumor_analysis(x, y, z):
    """Segment tumor into necrotic core, enhancing, and edema."""
    
    # Check if in brain
    br = math.sqrt(((x-brain_center[0])/brain_radii[0])**2 + 
                   ((y-brain_center[1])/brain_radii[1])**2 + 
                   ((z-brain_center[2])/brain_radii[2])**2)
    
    if br > 1.0:
        return 0, 0, 0, 0, 0, 0, 0
    
    # Distance from tumor center
    tumor_dist = math.sqrt((x-tumor_center[0])**2 + 
                           (y-tumor_center[1])**2 + 
                           (z-tumor_center[2])**2)
    
    # Normal brain tissue
    t1_pre = 700
    t1_post = 700  # No enhancement
    t2_flair = 80
    
    # Tumor zones (BraTS-style segmentation)
    if tumor_dist < tumor_radius * 0.25:
        # Necrotic core (central)
        tumor_label = 1
        t1_pre = 400
        t1_post = 450  # Minimal enhancement
        t2_flair = 300  # Hyperintense
        
    elif tumor_dist < tumor_radius * 0.5:
        # Enhancing tumor (active tumor rim)
        tumor_label = 2
        t1_pre = 600
        t1_post = 1200  # Strong enhancement with contrast
        t2_flair = 200
        
    elif tumor_dist < tumor_radius * 0.75:
        # Non-enhancing tumor / infiltrating
        tumor_label = 3
        t1_pre = 650
        t1_post = 700  # No enhancement
        t2_flair = 180
        
    elif tumor_dist < tumor_radius:
        # Peritumoral edema (FLAIR hyperintense)
        tumor_label = 4
        t1_pre = 750
        t1_post = 760
        t2_flair = 250  # Bright on FLAIR
        
    else:
        tumor_label = 0  # Normal brain
    
    # Whole tumor mask (all tumor zones)
    whole_tumor = 1 if tumor_label > 0 else 0
    
    # Tumor core (enhancing + necrotic)
    tumor_core = 1 if tumor_label in [1, 2] else 0
    
    # Enhancement ratio
    if t1_pre > 0:
        enhancement = (t1_post - t1_pre) / t1_pre
    else:
        enhancement = 0
    
    return tumor_label, t1_pre, t1_post, t2_flair, whole_tumor, tumor_core, enhancement

tumor_labels = []
t1_pre_list = []
t1_post_list = []
flair_list = []
whole_tumor = []
tumor_core = []
enhancement = []

for k in range(nz):
    z = origin[2] + k * spacing
    for j in range(ny):
        y = origin[1] + j * spacing
        for i in range(nx):
            x = origin[0] + i * spacing
            
            tl, t1p, t1c, fl, wt, tc, en = get_tumor_analysis(x, y, z)
            tumor_labels.append(tl)
            t1_pre_list.append(t1p)
            t1_post_list.append(t1c)
            flair_list.append(fl)
            whole_tumor.append(wt)
            tumor_core.append(tc)
            enhancement.append(en)

with open("tumor_segmentation.vtk", "w") as f:
    f.write("# vtk DataFile Version 2.0\nBrain Tumor Segmentation (GBM)\nASCII\n")
    f.write(f"DATASET STRUCTURED_POINTS\nDIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {origin[0]} {origin[1]} {origin[2]}\n")
    f.write(f"SPACING {spacing} {spacing} {spacing}\n")
    f.write(f"POINT_DATA {nx*ny*nz}\n")
    
    for name, data in [("tumor_zone", tumor_labels), ("T1_pre_contrast", t1_pre_list),
                       ("T1_post_contrast", t1_post_list), ("T2_FLAIR", flair_list),
                       ("whole_tumor_mask", whole_tumor), ("tumor_core_mask", tumor_core),
                       ("enhancement_ratio", enhancement)]:
        f.write(f"SCALARS {name} float\nLOOKUP_TABLE default\n")
        for v in data:
            f.write(f"{v:.3f}\n")

# Calculate tumor volumes
voxel_vol = spacing**3 / 1000  # cm³
necrotic_vol = sum(1 for t in tumor_labels if t == 1) * voxel_vol
enhancing_vol = sum(1 for t in tumor_labels if t == 2) * voxel_vol
nonenhancing_vol = sum(1 for t in tumor_labels if t == 3) * voxel_vol
edema_vol = sum(1 for t in tumor_labels if t == 4) * voxel_vol
total_vol = necrotic_vol + enhancing_vol + nonenhancing_vol + edema_vol

with open("tumor_volumetrics.txt", "w") as f:
    f.write("BRAIN TUMOR VOLUMETRIC ANALYSIS\n")
    f.write("================================\n\n")
    f.write("Tumor Type: Glioblastoma (WHO Grade IV)\n")
    f.write(f"Location: Right Frontal Lobe\n\n")
    f.write("Volume Measurements:\n")
    f.write(f"  Necrotic Core:      {necrotic_vol:.2f} cm³\n")
    f.write(f"  Enhancing Tumor:    {enhancing_vol:.2f} cm³\n")
    f.write(f"  Non-Enhancing:      {nonenhancing_vol:.2f} cm³\n")
    f.write(f"  Peritumoral Edema:  {edema_vol:.2f} cm³\n")
    f.write(f"  ─────────────────────────────\n")
    f.write(f"  Total Lesion:       {total_vol:.2f} cm³\n\n")
    f.write(f"Tumor Core Volume:    {necrotic_vol + enhancing_vol:.2f} cm³\n")
    f.write(f"Enhancement Ratio:    {enhancing_vol/(necrotic_vol+enhancing_vol+0.01)*100:.1f}%\n")

print("Generated: tumor_segmentation.vtk")
print("Generated: tumor_volumetrics.txt")
print(f"Total tumor volume: {total_vol:.1f} cm³")
