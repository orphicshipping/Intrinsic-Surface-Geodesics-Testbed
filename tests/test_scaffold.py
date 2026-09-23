import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProjectContractTests(unittest.TestCase):
    def test_manifest_declares_an_experimental_bounded_project(self) -> None:
        payload = json.loads((ROOT / "portfolio-project.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["schema"], "portfolio-project-v1")
        self.assertEqual(payload["project"], "Intrinsic-Surface-Geodesics-Testbed")
        self.assertEqual(payload["status"], "experimental")
        self.assertIn("edge-dijkstra", payload["implemented"])
        self.assertIn("continuous-surface-geodesic-solver", payload["not_implemented"])
        self.assertIn("mesh-provenance", payload["required_evidence"])
        self.assertIn("scanner-calibration", payload["does_not_own"])

    def test_readme_distinguishes_edge_baseline_from_continuous_solver(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        self.assertIn("status: experimental", readme)
        self.assertIn("edge-constrained upper bound", readme)
        self.assertIn("continuous surface geodesic solver is not implemented", readme)


if __name__ == "__main__":
    unittest.main()
