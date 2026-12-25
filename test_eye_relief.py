import unittest
import numpy as np
from eyebox import throughput, worst_field
from eye_relief import axial_limit


class AxialTests(unittest.TestCase):
    def test_continuous_threshold_bracket(self):
        z = axial_limit()
        self.assertAlmostEqual(float(worst_field(3, 2, 7, dz=z)), .8, places=12)
        self.assertGreater(float(worst_field(3, 2, 7, dz=z-.001)), .8)
        self.assertLess(float(worst_field(3, 2, 7, dz=z+.001)), .8)
        self.assertGreater(z, 5)
        self.assertLess(z, 6)

    def test_signed_offset_and_monotonicity(self):
        z = np.linspace(0, 10, 101)
        v = worst_field(3, 2, 7, dz=z)
        np.testing.assert_allclose(v, worst_field(3, 2, 7, dz=-z))
        self.assertTrue(np.all(np.diff(v) <= 1e-12))

    def test_independent_field_and_position_sweep(self):
        # Direct bundle centers, without the absolute-value farthest-corner formula.
        angles_x, angles_y = np.meshgrid(np.linspace(-20,20,13), np.linspace(-15,15,11))
        x, y = np.meshgrid(np.linspace(-3,3,9), np.linspace(-2,2,7))
        for z in [-6., 0., axial_limit(), 6.]:
            d = np.hypot(x[...,None,None]-z*np.tan(np.deg2rad(angles_x)),
                         y[...,None,None]-z*np.tan(np.deg2rad(angles_y)))
            direct = throughput(d, 7).min()
            self.assertAlmostEqual(float(direct), float(worst_field(3, 2, 7, dz=z)), places=12)


if __name__ == '__main__':
    unittest.main()
