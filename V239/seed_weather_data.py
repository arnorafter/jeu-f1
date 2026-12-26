"""Load immutable weather optimum seed snapshots."""
import json
from pathlib import Path
_ROOT = Path(__file__).parent
WET_2027 = json.loads((_ROOT / "optima_wet_2027.json").read_text(encoding="utf-8"))
SOAKED_2027 = json.loads((_ROOT.parent / "V240" / "optima_soaked_2027.json").read_text(encoding="utf-8"))
