import unittest
from dataclasses import dataclass
from f1_vehicle_potential_v92 import *

@dataclass(frozen=True)
class Profile: team: str
@dataclass(frozen=True)
class Car:
    car_id: str
    profile: Profile
    base_lap_time_s: float

class TestV92(unittest.TestCase):
    def test_reference_totals(self):
        self.assertEqual([sum(v) for v in MOTOR.values()],[280]*4)
        self.assertEqual([sum(v[1:]) for v in CHASSIS.values()],[420]*6)
        self.assertEqual(len(GP_NAMES),18)
    def test_weights_average_one(self):
        for j in range(10):
            self.assertAlmostEqual(sum(row[j] for row in WEIGHTS)/18,1.0,places=10)
    def test_all_108_workbook_cells(self):
        # Golden results from the workbook tab "Écarts par GP", rounded to 6 decimals.
        expected = [
        [-.012423,.111804,.105913,.053692,-.038565,-.060488],
        [.028865,-.052824,.022325,-.044019,.003821,.059030],
        [.003948,.057862,.023870,.034276,.027922,-.039460],
        [-.062538,-.139728,-.185855,-.026514,.042763,.081404],
        [-.039671,.012433,-.039197,.031352,.012597,-.013022],
        [.016958,-.004625,-.025473,-.009406,-.000257,-.021855],
        [-.050757,.077158,.099682,.042251,-.095384,-.026688],
        [.025611,.202657,.256981,.053714,-.148562,-.123560],
        [.041481,-.129550,-.071657,-.078792,.044036,.089144],
        [-.039055,.016002,.004398,.024364,-.016995,.000676],
        [-.014042,-.023611,-.028285,.004087,.041970,.031430],
        [.007006,-.081483,-.069742,-.023700,.101450,.078981],
        [-.083815,.023841,-.153596,.081831,.088843,-.048515],
        [-.056015,-.012600,-.133907,.031042,.011226,-.040736],
        [.010767,.089853,.035591,.041056,-.005840,-.084148],
        [.071565,.010864,.119032,-.049579,-.064606,.002885],
        [.064215,-.072271,.005310,-.071302,.003037,.048769],
        [.087901,-.085784,.034609,-.094352,-.007456,.066154],
        ]
        teams=("Ferrari","McLaren","Mercedes","Benetton","Williams","Red Bull")
        self.assertEqual(len(expected),18)
        for gp,row in zip(GP_NAMES,expected):
            for team,want in zip(teams,row):
                self.assertAlmostEqual(calculate_vehicle_potential_v92(gp,team).total_gain_s_per_lap,want,places=6)
    def test_grid_adapter_sign_and_no_mutation(self):
        cars=[Car(f"{t}-{n}",Profile(t),90.0) for t in CHASSIS for n in range(3)]
        out=prepare_grid_v92(cars,"Abu Dhabi")
        self.assertEqual((len(out.cars),len(out.potentials)),(18,6))
        for old,new in zip(cars,out.cars):
            p=calculate_vehicle_potential_v92("Abu Dhabi",old.profile.team)
            self.assertAlmostEqual(new.base_lap_time_s,90-p.total_gain_s_per_lap)
            self.assertEqual(old.base_lap_time_s,90.0)
    def test_fail_closed(self):
        with self.assertRaises(ValueError): calculate_vehicle_potential_v92("Atlantis","Ferrari")
        with self.assertRaises(ValueError): prepare_grid_v92([],"Abu Dhabi")

if __name__=="__main__": unittest.main()
