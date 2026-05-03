# Neuroimaging & Brain Analysis - 3D Slicer Portfolio
**Author: Brittany Smith**  
**Medical Imaging Specialist**

---

## Project Overview

Comprehensive neuroimaging analysis pipeline using 3D Slicer for brain MRI segmentation, tumor volumetrics, white matter tractography, and cortical surface mapping. This portfolio demonstrates advanced medical image processing workflows with ParaView visualization.

---

## Contents (4 VTK files + reports)

### brain-segmentation/
**Multi-Structure Brain MRI Segmentation**
- `brain_segmentation.vtk` - 211,250 point brain model

| Scalar | Description |
|--------|-------------|
| tissue_label | 0=BG, 1=GM, 2=WM, 3=Deep GM, 4=CSF, 5=Cerebellum, 6=Brainstem |
| T1_intensity | Simulated T1-weighted signal |
| T2_intensity | Simulated T2-weighted signal |
| gray_matter_probability | GM segmentation confidence |
| white_matter_probability | WM segmentation confidence |

### tumor-analysis/
**Glioblastoma Segmentation (BraTS-style)**
- `tumor_segmentation.vtk` - 162,000 point tumor model
- `tumor_volumetrics.txt` - Volume measurements

| Scalar | Description |
|--------|-------------|
| tumor_zone | 0=normal, 1=necrotic, 2=enhancing, 3=non-enhancing, 4=edema |
| T1_pre_contrast | Pre-gadolinium intensity |
| T1_post_contrast | Post-gadolinium intensity |
| T2_FLAIR | FLAIR hyperintensity |
| enhancement_ratio | (Post-Pre)/Pre contrast |

**Tumor Volumes:**
- Necrotic Core: ~2 cm³
- Enhancing Tumor: ~5 cm³
- Peritumoral Edema: ~10 cm³

### tractography/
**White Matter Fiber Tracking (DTI)**
- `tractography_dti.vtk` - 136,125 point diffusion model

| Scalar | Description |
|--------|-------------|
| tract_label | 1=CC, 2=CST, 3=Arcuate, 4=Cingulum, 5=SLF, 6=Optic |
| fractional_anisotropy | FA (0-1, higher = more directional) |
| mean_diffusivity | MD (×10⁻³ mm²/s) |
| principal_direction | Primary eigenvector (for streamlines) |

**Major Tracts Identified:**
- Corpus Callosum (FA > 0.7)
- Corticospinal Tract (FA > 0.6)
- Arcuate Fasciculus (FA > 0.5)

### cortical-mapping/
**Cortical Surface Analysis (FreeSurfer-style)**
- `cortical_mapping.vtk` - 180,000 point cortical model
- `cortical_statistics.txt` - Regional statistics

| Scalar | Description |
|--------|-------------|
| cortical_thickness_mm | 1.5-5.0 mm range |
| mean_curvature | Sulci (-) vs Gyri (+) |
| sulcal_depth_mm | Distance to surface |
| parcellation_region | Functional area labels |
| fMRI_activation_T | T-score for motor task |

---

## 3D Slicer Workflow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   DICOM     │───▶│  3D SLICER  │───▶│  PARAVIEW   │
│   Import    │    │ Segmentation│    │ Visualization│
└─────────────┘    └─────────────┘    └─────────────┘
                          │
              ┌───────────┼───────────┐
              ▼           ▼           ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ Segment  │ │   DTI    │ │ Surface  │
        │  Editor  │ │ Tractog. │ │  Recon.  │
        └──────────┘ └──────────┘ └──────────┘
```

---

## ParaView Visualization

### Brain Tissue Segmentation
```
1. Open brain_segmentation.vtk
2. Threshold → tissue_label → 1 to 6
3. Color by tissue_label
4. Use discrete colormap (6 colors)
```

### Tumor Visualization
```
1. Open tumor_segmentation.vtk
2. Contour → tumor_zone → values 1,2,3,4
3. Color: Red=necrotic, Yellow=enhancing, 
   Green=infiltrating, Blue=edema
```

### Tractography Streamlines
```
1. Open tractography_dti.vtk
2. Threshold → fractional_anisotropy > 0.3
3. Glyph filter → Arrows → principal_direction
4. OR: Stream Tracer for fiber bundles
5. Color by tract_label
```

### Cortical Thickness
```
1. Open cortical_mapping.vtk
2. Contour → cortex_mask → 0.5
3. Color by cortical_thickness_mm
4. Range: 1.5-4.5 mm (hot colormap)
```

---

## Clinical Applications

| Analysis | Clinical Use |
|----------|--------------|
| Brain Segmentation | Atrophy measurement, volumetrics |
| Tumor Segmentation | Surgical planning, treatment response |
| Tractography | Pre-surgical mapping, connectivity |
| Cortical Mapping | Neurodegenerative disease, development |

---

## 3D Slicer Extensions Used

- **Segment Editor** - Manual/semi-auto segmentation
- **SlicerDMRI** - Diffusion MRI processing
- **FreeSurfer** - Cortical reconstruction
- **BRAINSTools** - Registration and atlas

---

## Requirements
- ParaView 5.x
- 3D Slicer 5.x (optional)
- Python 3.x

---

## Contact
**Brittany Smith**  
Medical Imaging Specialist

## License
MIT License - See LICENSE file
