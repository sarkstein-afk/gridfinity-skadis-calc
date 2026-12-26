#!/usr/bin/env python3
"""Gridfinity & IKEA Skadis Parametric Dimension Calculator + Watertight STL Test Block Generator (MIT).

Zero external dependencies (pure Python 3 standard library).
Specs:
- Gridfinity: 42.0 mm XY grid pitch, 0.5 mm total clearance, 7.0 mm U height increment,
  4.4 mm stacking lip, Ø6.2 x 2.2 mm magnet pocket centers at ±13.0 mm per cell.
- IKEA Skadis: 40.0 mm horizontal slot pitch, 20.0 mm vertical staggered pitch (20.0 mm odd-row offset),
  5.0 x 15.0 mm rounded slot, 5.0 mm board thickness, 4.6 mm sideways-printed T-lock cleat width.
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path
from typing import Dict, List, Tuple


def calc_gridfinity(units_x: int, units_y: int, units_z: int, wall_mm: float = 1.2, clearance_mm: float = 0.5) -> Dict[str, object]:
    if units_x < 1 or units_y < 1 or units_z < 1:
        raise ValueError("Gridfinity units must be >= 1")
    outer_x = round(units_x * 42.0 - clearance_mm, 2)
    outer_y = round(units_y * 42.0 - clearance_mm, 2)
    body_h = round(units_z * 7.0, 2)
    total_h_with_lip = round(body_h + 4.4, 2)
    inner_x = round(outer_x - 2.0 * wall_mm, 2)
    inner_y = round(outer_y - 2.0 * wall_mm, 2)
    inner_depth = round(max(1.0, body_h - 7.0), 2)

    # Magnet hole centers (relative to bin bottom-left corner)
    magnet_centers: List[Tuple[float, float]] = []
    for ix in range(units_x):
        for iy in range(units_y):
            cx = (ix + 0.5) * 42.0 - clearance_mm / 2.0
            cy = (iy + 0.5) * 42.0 - clearance_mm / 2.0
            for dx in (-13.0, 13.0):
                for dy in (-13.0, 13.0):
                    magnet_centers.append((round(cx + dx, 2), round(cy + dy, 2)))

    # Conservative shell + base estimate for PLA mass (g)
    base_vol_cm3 = (outer_x * outer_y * 5.0) / 1000.0
    wall_vol_cm3 = (2 * (outer_x + outer_y) * wall_mm * max(0.0, body_h - 5.0)) / 1000.0
    est_pla_g = round((base_vol_cm3 * 0.55 + wall_vol_cm3 * 0.95) * 1.24, 1)

    return {
        "system": "Gridfinity",
        "grid_units": f"{units_x}x{units_y}x{units_z}U",
        "outer_mm": [outer_x, outer_y, body_h],
        "outer_with_stack_lip_mm": [outer_x, outer_y, total_h_with_lip],
        "inner_cavity_mm": [inner_x, inner_y, inner_depth],
        "magnet_spec": "6x2mm cylinder (hole Ø6.2 x 2.2mm)",
        "magnet_count": len(magnet_centers),
        "magnet_centers_mm": magnet_centers[:8],
        "est_pla_g": est_pla_g,
        "fits_a1_mini_180": outer_x <= 176.0 and outer_y <= 176.0,
        "fits_bambu_256": outer_x <= 250.0 and outer_y <= 250.0,
    }


def calc_skadis(hook_cols: int, row_span: int = 2, board_thickness_mm: float = 5.0, slot_clearance_mm: float = 0.4) -> Dict[str, object]:
    if hook_cols < 1 or row_span < 1:
        raise ValueError("hook_cols and row_span must be >= 1")
    center_span_x = round((hook_cols - 1) * 40.0, 2)
    recommended_module_width = round(center_span_x + 36.0, 2)
    vertical_span_y = round(row_span * 20.0, 2)
    cleat_width_mm = round(5.0 - slot_clearance_mm, 2)
    cleat_neck_depth_mm = round(board_thickness_mm + 0.3, 2)
    return {
        "system": "IKEA Skadis",
        "hook_columns": hook_cols,
        "horizontal_pitch_mm": 40.0,
        "vertical_stagger_pitch_mm": 20.0,
        "slot_size_mm": [5.0, 15.0],
        "hook_center_span_x_mm": center_span_x,
        "recommended_module_width_mm": recommended_module_width,
        "vertical_span_y_mm": vertical_span_y,
        "sideways_t_cleat_width_mm": cleat_width_mm,
        "sideways_t_cleat_neck_depth_mm": cleat_neck_depth_mm,
        "print_tip": "Print T-lock cleats flat on their side (XY plane) so continuous filament perimeters carry shear load (~3x stronger than vertical Z-layer hooks, 100% support-free).",
    }


def export_box_stl(path: str | Path, lx: float, ly: float, lz: float) -> Dict[str, object]:
    """Generate a mathematically watertight binary STL calibration block (zero dependencies)."""
    verts = [
        (0.0, 0.0, 0.0), (lx, 0.0, 0.0), (lx, ly, 0.0), (0.0, ly, 0.0),
        (0.0, 0.0, lz), (lx, 0.0, lz), (lx, ly, lz), (0.0, ly, lz),
    ]
    tris = [
        (0, 2, 1), (0, 3, 2),  # bottom (-Z)
        (4, 5, 6), (4, 6, 7),  # top (+Z)
        (0, 1, 5), (0, 5, 4),  # front (-Y)
        (2, 3, 7), (2, 7, 6),  # back (+Y)
        (1, 2, 6), (1, 6, 5),  # right (+X)
        (3, 0, 4), (3, 4, 7),  # left (-X)
    ]
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    header = f"Gridfinity/Skadis Calibration Block {lx:.1f}x{ly:.1f}x{lz:.1f}mm".encode("ascii")[:80].ljust(80, b" ")
    with out.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        for i0, i1, i2 in tris:
            a, b, c = verts[i0], verts[i1], verts[i2]
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            nlen = (nx * nx + ny * ny + nz * nz) ** 0.5 or 1.0
            f.write(struct.pack("<3f3f3f3fH", nx / nlen, ny / nlen, nz / nlen, *a, *b, *c, 0))
    return {"stl_path": str(out), "triangles": len(tris), "bbox_mm": [lx, ly, lz], "volume_cm3": round((lx * ly * lz) / 1000.0, 3)}


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gridfinity & IKEA Skadis parametric dimension calculator + STL test gauge exporter.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("gridfinity", help="Calculate Gridfinity bin dimensions")
    g.add_argument("x", type=int, help="Grid units X (42mm pitch)")
    g.add_argument("y", type=int, help="Grid units Y (42mm pitch)")
    g.add_argument("u", type=int, help="Height units U (7mm pitch)")
    g.add_argument("--wall", type=float, default=1.2)
    g.add_argument("--export-stl", type=str, default=None, help="Export outer footprint calibration block STL")

    s = sub.add_parser("skadis", help="Calculate IKEA Skadis pegboard hook layout")
    s.add_argument("cols", type=int, help="Number of horizontal hook columns (40mm pitch)")
    s.add_argument("--rows", type=int, default=2, help="Vertical row span (20mm pitch)")
    s.add_argument("--export-cleat-gauge", type=str, default=None, help="Export 4.6x14.6x5.3mm slot fit test block STL")

    args = ap.parse_args(argv)
    if args.cmd == "gridfinity":
        res = calc_gridfinity(args.x, args.y, args.u, wall_mm=args.wall)
        if args.export_stl:
            res["exported_stl"] = export_box_stl(args.export_stl, res["outer_mm"][0], res["outer_mm"][1], 5.0)
    else:
        res = calc_skadis(args.cols, row_span=args.rows)
        if args.export_cleat_gauge:
            res["exported_stl"] = export_box_stl(args.export_cleat_gauge, res["sideways_t_cleat_width_mm"], 14.6, res["sideways_t_cleat_neck_depth_mm"])

    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
