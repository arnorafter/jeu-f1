import math
import unittest
from V138.f1_gps_sample_projection_v138 import project_gps_samples_to_portions_v138, transform_gps_points_v138

class V138Tests(unittest.TestCase):
    def setUp(self):
        self.track=[(0.,0.),(10.,0.),(10.,10.),(0.,10.)]
        self.portions=[{"start":0,"end":1,"category":"straight"},{"start":2,"end":3,"category":"slow"}]
    def test_projects_samples_to_expected_portions(self):
        result=project_gps_samples_to_portions_v138(track_points=self.track,gps_points=[(2.,.5),(9.5,4.),(4.,9.5)],alignment={"scale":1,"rotation_rad":0,"translation_x_m":0,"translation_y_m":0,"mirrored":False},portions=self.portions)
        self.assertEqual(result["portion_indices"],[0,0,1])
        self.assertEqual(result["track_direction"], "forward")
        self.assertLess(result["max_error_m"],.6)
        self.assertFalse(result["production_chronos_modified"])
    def test_transform_applies_mirror_rotation_scale_translation(self):
        result=transform_gps_points_v138([(2.,3.)],{"scale":2,"rotation_rad":math.pi/2,"translation_x_m":5,"translation_y_m":-1,"mirrored":True})
        self.assertAlmostEqual(result[0][0],11.)
        self.assertAlmostEqual(result[0][1],3.)
    def test_large_mismatch_is_reported(self):
        result=project_gps_samples_to_portions_v138(track_points=self.track,gps_points=[(100.,100.),(101.,100.)],alignment={"scale":1,"rotation_rad":0,"translation_x_m":0,"translation_y_m":0,"mirrored":False},portions=self.portions)
        self.assertGreater(result["mean_error_m"],100)
    def test_invalid_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError,"finite"):
            transform_gps_points_v138([(float("nan"),0)],{"scale":1,"rotation_rad":0,"translation_x_m":0,"translation_y_m":0,"mirrored":False})
        with self.assertRaisesRegex(ValueError,"missing"):
            transform_gps_points_v138([(0,0)],{"scale":1})

if __name__ == "__main__":
    unittest.main()
