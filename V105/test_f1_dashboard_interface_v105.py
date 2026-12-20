from pathlib import Path
import unittest

HTML = Path(__file__).with_name("index.html").read_text(encoding="utf-8")


class V105DashboardInterfaceTests(unittest.TestCase):
    def test_mobile_ready_standalone_dashboard(self):
        self.assertIn('name="viewport"', HTML)
        self.assertIn("@media(max-width:480px)", HTML)
        self.assertIn('id="jsonFile"', HTML)
        self.assertIn('id="dashboard"', HTML)

    def test_all_four_navigation_sections_exist(self):
        for section in ("drivers", "teams", "rounds", "events"):
            self.assertIn('data-tab="' + section + '"', HTML)
            self.assertIn('id="tab-' + section + '"', HTML)

    def test_grand_prix_rows_expand_to_full_18_car_classification(self):
        self.assertIn('<details class="round-detail">', HTML)
        self.assertIn("x.classification.map(row=>", HTML)
        self.assertIn("row.elapsed_s", HTML)
        self.assertIn("Tours Safety Car :", HTML)

    def test_team_management_view_uses_championship_data(self):
        self.assertIn('data-tab="team"', HTML)
        self.assertIn('id="teamSelect"', HTML)
        self.assertIn('p.driver_championship.filter(x=>x.team===selectedTeam)', HTML)
        self.assertIn('f1-manager-selected-team', HTML)

    def test_import_contract_fails_closed_on_inconsistent_data(self):
        self.assertIn("p.schema_version!==1", HTML)
        self.assertIn("p.driver_championship.length!==18", HTML)
        self.assertIn("p.team_championship.length!==6", HTML)
        self.assertIn("Math.abs(d-t)>0.000001", HTML)
        self.assertIn("Aucune donnée fictive n'est affichée", HTML)

    def test_no_external_runtime_dependency(self):
        self.assertNotIn("<script src=", HTML)
        self.assertNotIn("https://", HTML)
        self.assertIn('rel="manifest"', HTML)


if __name__ == "__main__":
    unittest.main()
