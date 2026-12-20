from pathlib import Path
import json
import unittest
ROOT=Path(__file__).parent
APP=ROOT.parent/"V105"
class V106PwaTests(unittest.TestCase):
 def test_manifest_is_valid_and_installable(self):
  p=json.loads((APP/"manifest.webmanifest").read_text(encoding="utf-8"))
  self.assertEqual(p["display"],"standalone"); self.assertEqual(p["lang"],"fr-FR")
  self.assertEqual(p["start_url"],"./index.html")
 def test_offline_shell_and_icon_are_present(self):
  sw=(APP/"sw.js").read_text(encoding="utf-8"); html=(APP/"index.html").read_text(encoding="utf-8")
  self.assertIn("caches.open(CACHE)",sw); self.assertIn('navigator.serviceWorker.register("./sw.js")',html)
  self.assertTrue((APP/"icon.svg").exists())
 def test_imported_season_is_persisted_and_restored(self):
  html=(APP/"index.html").read_text(encoding="utf-8")
  self.assertIn("localStorage.setItem(STORAGE_KEY",html); self.assertIn("localStorage.getItem(STORAGE_KEY)",html); self.assertIn("localStorage.removeItem(STORAGE_KEY)",html)
if __name__=="__main__": unittest.main()
