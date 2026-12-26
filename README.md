# Gridfinity & IKEA Skadis Parametric Calculator + STL Gauge CLI (MIT)

![IKEA Skadis x Gridfinity 15-Part Workbench Kit](https://sarkstein-afk.github.io/xuanchuang-3d-studio/assets/sku06_hero.jpg)

Zero-dependency Python 3 CLI for computing exact **Gridfinity** (`42mm` pitch / `7mm U` height / magnet coordinates) and **IKEA Skadis** (`40×20mm` staggered pitch / `4.6mm` sideways T-lock cleat clearances) dimensions — plus exporting watertight binary `.STL` fit-check blocks with no CAD software installed.

## Quick Start
```bash
# Calculate a Gridfinity 2x4x6U organizer bin & export a 5mm baseplate footprint STL
python gridfinity_skadis_calc.py gridfinity 2 4 6 --export-stl gridfinity_2x4_test.stl

# Calculate a 3-column IKEA Skadis pegboard module & export a sideways T-cleat fit gauge STL
python gridfinity_skadis_calc.py skadis 3 --rows 2 --export-cleat-gauge skadis_slot_test.stl
```

## Ready-to-Print Audited Gridfinity & IKEA Skadis Kits (Launch Special Under $10)
- 🌐 **Free Browser STL Checker & 3D Print Cost Calculator**: https://sarkstein-afk.github.io/xuanchuang-3d-studio/#stl-checker
- 🧲 **SkadisGrid Pro (15-Part Single-Plate IKEA Skadis × Gridfinity Kit with 3×-Stronger Sideways T-Lock Cleats)** — From **$2.49**: https://sarkstein-afk.github.io/xuanchuang-3d-studio/#catalog
- 📦 **Bambu & Desk 4-in-1 Maker Pro CAD Bundle ($4.99 Launch Special)** — Includes Gridfinity 2×4 Bambu Hotend Maintenance Dock + SkadisGrid 15-Part Kit + MagSafe StandBy Dock + AMS Desiccant Kit (STL + 1-Plate Bambu 3MF + STEP + FreeCAD): https://sarkstein-afk.github.io/xuanchuang-3d-studio/#bundles
