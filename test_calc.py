import struct
import tempfile
import unittest
from pathlib import Path
from gridfinity_skadis_calc import calc_gridfinity, calc_skadis, export_box_stl


class TestGridfinitySkadisCalc(unittest.TestCase):
    def test_gridfinity_2x4x6u(self):
        r = calc_gridfinity(2, 4, 6)
        self.assertEqual(r["outer_mm"], [83.5, 167.5, 42.0])
        self.assertEqual(r["outer_with_stack_lip_mm"], [83.5, 167.5, 46.4])
        self.assertEqual(r["magnet_count"], 32)
        self.assertTrue(r["fits_a1_mini_180"])

    def test_skadis_3col(self):
        r = calc_skadis(3, row_span=2)
        self.assertEqual(r["hook_center_span_x_mm"], 80.0)
        self.assertEqual(r["sideways_t_cleat_width_mm"], 4.6)
        self.assertEqual(r["sideways_t_cleat_neck_depth_mm"], 5.3)

    def test_stl_export_watertight(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "gauge.stl"
            meta = export_box_stl(out, 41.5, 41.5, 5.0)
            data = out.read_bytes()
            tri_count = struct.unpack("<I", data[80:84])[0]
            self.assertEqual(tri_count, 12)
            self.assertEqual(len(data), 84 + 12 * 50)
            self.assertAlmostEqual(meta["volume_cm3"], 8.611, places=3)


if __name__ == "__main__":
    unittest.main()
