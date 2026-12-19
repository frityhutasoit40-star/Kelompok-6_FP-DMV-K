"""Offline smoke test: verify the packaged dashboard is self-contained."""
from pathlib import Path
import base64
import csv
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dashboard_bundle import build_dashboard

dashboard = ROOT / "dashboard"
html = build_dashboard(dashboard)
assert "Group 3" in html
assert "Breast Mass Assessment" in html
assert "Upload FNA Dataset" in html
assert "Research Lab" in html
assert "Breast Health Education" in html
assert '<script src="portal.js">' not in html
assert '<script src="research-upload.js">' not in html
assert 'href="portal.css"' not in html
assert "__RESEARCH_B64__" not in html
assert "__TEMPLATE_B64__" not in html
assert "__BUNDLE__" not in html
encoded = re.search(r'const encoded = "([A-Za-z0-9+/=]+)";', html).group(1)
research = base64.b64decode(encoded).decode("utf-8")
assert "Group 3" in research and "data:image/" in research
assert not re.search(r'src="assets/', research)
assert "breast-insights-close-research" in research
model = json.loads((dashboard / "model.json").read_text())
assert len(model["models"]) == 5 and len(model["features"]) == 5
assert abs(model["low"] - 0.06220039812657967) < 1e-9
assert abs(model["high"] - 0.8905) < 1e-9
with open(dashboard / "wdbc_benchmark.csv", newline="", encoding="utf-8") as f:
    assert len(list(csv.DictReader(f))) == 569
print("PASS: package, local assets, research view, model and WDBC data verified.")
