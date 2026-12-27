import unittest
import numpy as np
from V186.telemetry_geometry_pipeline_v186 import (
    align_closed_track, project_to_closed_centerline, unwrap_lap_distance,
    synchronize_car_data_to_gps, synchronize_car_data_to_gps_with_mask, split_interval_at_boundaries,
)

def track(n=500):
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    r = 500 + 40*np.sin(3*t) + 15*np.sin(5*t+.3)
    return np.column_stack((r*np.cos(t), .75*r*np.sin(t)))

class TelemetryGeometryPipelineTests(unittest.TestCase):
    def test_projection_and_unwrap_forward_reverse(self):
        line=track(); gps=line[np.arange(40,440,4)]
        wrapped,error,_,length=project_to_closed_centerline(gps,line)
        distance,direction=unwrap_lap_distance(wrapped,length)
        self.assertEqual(direction,"forward"); self.assertTrue(np.all(np.diff(distance)>0))
        self.assertLess(float(np.max(error)),1e-6)
        rev,_,_,_=project_to_closed_centerline(gps[::-1],line)
        rev_distance,rev_direction=unwrap_lap_distance(rev,length)
        self.assertEqual(rev_direction,"reverse"); self.assertTrue(np.all(np.diff(rev_distance)>0))

    def test_rigid_alignment_rotation_translation_no_scale(self):
        line=track(); source=line[::3]; a=np.deg2rad(45)
        rot=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        gps=(source-np.array([120.,-85.]))@rot.T
        aligned,rmse=align_closed_track(gps,line)
        self.assertLess(rmse,.5)
        self.assertLess(float(np.median(np.linalg.norm(aligned-source,axis=1))),.5)

    def test_sync_interpolates_and_refuses_extrapolation_or_gaps(self):
        synced=synchronize_car_data_to_gps([.1,.3,.7],[0,.5,1],[0,50,100])
        np.testing.assert_allclose(synced,[10,30,70])
        with self.assertRaisesRegex(ValueError,"extrapolation"):
            synchronize_car_data_to_gps([-.1,.3],[0,.5],[0,50])
        with self.assertRaisesRegex(ValueError,"gap"):
            synchronize_car_data_to_gps([.1,.3],[0,2],[0,50])

    def test_split_conserves_distance_at_portion_and_lap_boundaries(self):
        pieces=split_interval_at_boundaries(90,120,300,[0,100,110],100)
        self.assertEqual(len(pieces),3)
        np.testing.assert_allclose([p["distance_m"] for p in pieces],[100,100,100])
        self.assertAlmostEqual(sum(p["distance_m"] for p in pieces),300)

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError): unwrap_lap_distance([0,10,5],100)
        with self.assertRaises(ValueError): synchronize_car_data_to_gps([0,1],[0,0],[0,1])
        with self.assertRaises(ValueError): split_interval_at_boundaries(10,10,3,[],100)

if __name__ == "__main__":
    unittest.main()
