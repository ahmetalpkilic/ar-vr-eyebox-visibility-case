import unittest
import numpy as np
from eyebox import throughput, worst_field, metrics

class GeometryTests(unittest.TestCase):
    def test_limits_and_equal_disks(self):
        np.testing.assert_allclose(throughput([0, 3, 7], 5, 2), [1, 1, 0])
        self.assertAlmostEqual(float(throughput(0, 1, 2)), .25)
        self.assertAlmostEqual(float(throughput(2, 2, 2)), 2/3-np.sqrt(3)/(2*np.pi))

    def test_independent_area_quadrature(self):
        # Cartesian integration is independent of circular-sector implementation.
        axis = (np.arange(1000)+.5)*4/1000-2
        x, y = np.meshgrid(axis, axis)
        for d in [3.2, 5., 6.8]:
            area = np.sum((x*x+y*y <= 4) & ((x-d)**2+y*y <= 25))*(4/1000)**2
            self.assertAlmostEqual(float(throughput(d)), area/(4*np.pi), delta=8e-5)

    def test_continuous_field_bound(self):
        angles = np.linspace(-1,1,101)
        a, b = np.meshgrid(20*angles, 15*angles)
        d = np.hypot(1.3-5*np.tan(np.deg2rad(a)), -.7-5*np.tan(np.deg2rad(b)))
        self.assertAlmostEqual(float(throughput(d).min()), float(worst_field(1.3,-.7)))

    def test_design_and_grid_convergence(self):
        a, b, fine = metrics(5), metrics(7), metrics(7, .01)
        self.assertFalse(a['target_pass'])
        self.assertTrue(b['target_pass'])
        self.assertGreater(b['horizontal_centerline_width_mm'], a['horizontal_centerline_width_mm'])
        self.assertLess(abs(b['sampled_eyebox_area_mm2']-fine['sampled_eyebox_area_mm2']), .15)
        self.assertLessEqual(abs(b['horizontal_centerline_width_mm']-fine['horizontal_centerline_width_mm']), .041)

    def test_physical_monotonicity_and_invalid_input(self):
        d = np.linspace(0, 10, 1001)
        self.assertTrue(np.all(np.diff(throughput(d)) <= 1e-12))
        self.assertTrue(np.all(throughput(d, 7) >= throughput(d, 5)-1e-12))
        np.testing.assert_allclose(worst_field(d,0,dz=0), throughput(d))
        for R in [-1, 0, float('nan')]:
            with self.assertRaises(ValueError): throughput(0, R)
        with self.assertRaises(ValueError): throughput(-1)

if __name__ == '__main__':
    unittest.main()
