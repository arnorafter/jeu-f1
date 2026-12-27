import unittest

from V262.free_practice_contract_v262 import (
    FreePracticeContractError,
    build_public_classification_v262,
    validate_session_choices_v262,
)


def rows():
    result = []
    for index in range(18):
        result.append({
            "driver_id": f"D{index:02d}",
            "driver": f"Driver {index:02d}",
            "team": f"Team {index // 3}",
            "tyre_compound": ("soft", "medium", "hard")[index % 3],
            "elapsed_s": 90.0 + (17 - index) / 100 if index != 17 else None,
            "last_lap_s": 90.0 + index / 100,
            # These private values must never be copied into public output.
            "programme": "qualifying",
            "fuel_percent": 10,
        })
    return result


class FreePracticeContractV262Tests(unittest.TestCase):
    def test_all_approved_fuel_levels_and_programmes_are_accepted(self):
        for programme in ("race", "qualifying"):
            for fuel in (10, 25, 50, 100):
                self.assertEqual(
                    validate_session_choices_v262(1, programme, fuel, "soft")["fuel_percent"],
                    fuel,
                )

    def test_invalid_fuel_programme_session_and_compound_are_rejected(self):
        invalid = [
            (1, "race", 0, "soft"),
            (1, "race", 50.0, "soft"),
            (1, "sprint", 50, "soft"),
            (4, "race", 50, "soft"),
            (1, "race", 50, "unknown"),
        ]
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(FreePracticeContractError):
                validate_session_choices_v262(*args)

    def test_complete_18_driver_classification_is_sorted_and_keeps_no_time(self):
        report = build_public_classification_v262(rows())
        classification = report["classification"]
        self.assertEqual(len(classification), 18)
        timed = [item["elapsed_s"] for item in classification if item["elapsed_s"] is not None]
        self.assertEqual(timed, sorted(timed))
        self.assertEqual(classification[-1]["status"], "no_time")
        self.assertEqual([item["position"] for item in classification], list(range(1, 19)))
        self.assertTrue(report["complete_classification"])

    def test_public_projection_exposes_tyres_but_never_fuel_or_programme(self):
        report = build_public_classification_v262(rows())
        self.assertTrue(all(item["tyre_compound"] for item in report["classification"]))
        self.assertTrue(all("fuel_percent" not in item and "programme" not in item for item in report["classification"]))
        self.assertEqual(report["private_fields"], ["programme", "fuel_percent"])

    def test_incomplete_duplicate_or_invalid_classification_is_rejected(self):
        with self.assertRaisesRegex(FreePracticeContractError, "exactly 18"):
            build_public_classification_v262(rows()[:-1])
        duplicate = rows()
        duplicate[-1]["driver_id"] = duplicate[0]["driver_id"]
        with self.assertRaisesRegex(FreePracticeContractError, "unique"):
            build_public_classification_v262(duplicate)
        invalid_time = rows()
        invalid_time[0]["elapsed_s"] = float("nan")
        with self.assertRaisesRegex(FreePracticeContractError, "finite"):
            build_public_classification_v262(invalid_time)


if __name__ == "__main__":
    unittest.main()
