from copy import deepcopy
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

from intrinsic_surface_geodesics import canonical, digest, mesh_digest, run, validate_request

ROOT = Path(__file__).resolve().parents[1]


def example():
    return json.loads((ROOT / "examples/request.json").read_bytes())


def reseal(value):
    value["mesh"]["mesh_digest"] = mesh_digest(value["mesh"])
    return value


class NumericalTests(unittest.TestCase):
    def test_planar_surface_interior_is_shorter_than_edge_path(self):
        request = example()
        result = run(request)
        self.assertEqual(result["solution"]["target_path"], [0, 1, 2])
        self.assertEqual(result["solution"]["vertex_distances"], [0.0, 1.0, 2.0, 1.0])
        self.assertEqual(result["bounds"]["target_upper_bound"], 2.0)
        self.assertAlmostEqual(result["bounds"]["target_lower_bound"], math.sqrt(2))
        self.assertAlmostEqual(result["bounds"]["target_gap"], 2-math.sqrt(2))
        self.assertEqual(result["authority"]["continuous_surface_solver"], "not_implemented")
        self.assertEqual(result["mesh_quality"]["boundary_edge_count"], 4)

    def test_known_triangle_edge_and_source_identity(self):
        request = example()
        request["mesh"]["vertices"] = [[0, 0, 0], [3, 0, 0], [0, 4, 0]]
        request["mesh"]["triangles"] = [[0, 1, 2]]
        request["source_vertex"], request["target_vertex"] = 1, 2
        result = run(reseal(request))
        self.assertEqual(result["solution"]["target_distance"], 5)
        self.assertEqual(result["bounds"]["target_gap"], 0)
        request["target_vertex"] = 1
        self.assertEqual(run(request)["solution"]["target_path"], [1])
        self.assertEqual(run(request)["solution"]["target_distance"], 0.0)

    def test_rotation_translation_and_scale(self):
        original = run(example())
        for scale in (.001, 3.0, 1000.0):
            with self.subTest(scale=scale):
                request = example()
                # Rigid 3D rotation (x,y,z)->(z,x,y), then scale/translation.
                request["mesh"]["vertices"] = [[scale*z+2, scale*x-4, scale*y+3] for x,y,z in request["mesh"]["vertices"]]
                result = run(reseal(request))
                for actual, expected in zip(result["solution"]["vertex_distances"], original["solution"]["vertex_distances"]):
                    self.assertAlmostEqual(actual, scale*expected)
                self.assertAlmostEqual(result["bounds"]["target_lower_bound"], scale*math.sqrt(2))

    def test_folded_mesh_uses_edge_lengths_and_chord_is_only_lower_bound(self):
        request = example()
        # Two equilateral faces sharing 0-1, folded out of plane.
        request["mesh"]["vertices"] = [[0,0,0], [1,0,0], [.5,math.sqrt(3)/2,0], [.5,0,math.sqrt(3)/2]]
        request["mesh"]["triangles"] = [[0,1,2], [1,0,3]]
        request["source_vertex"], request["target_vertex"] = 2,3
        result = run(reseal(request))
        self.assertAlmostEqual(result["solution"]["target_distance"], 2)
        self.assertAlmostEqual(result["bounds"]["target_lower_bound"], math.sqrt(1.5))
        self.assertLess(math.sqrt(1.5), math.sqrt(3))  # continuous unfolded distance
        self.assertLess(math.sqrt(3), result["solution"]["target_distance"])

    def test_closed_manifold_vertex_links_are_accepted(self):
        request = example()
        request["mesh"]["vertices"] = [[0,0,0],[1,0,0],[0,1,0],[0,0,1]]
        request["mesh"]["triangles"] = [[0,2,1],[0,1,3],[1,2,3],[2,0,3]]
        result = run(reseal(request))
        self.assertEqual(result["mesh_quality"]["boundary_edge_count"], 0)
        self.assertEqual(result["mesh_quality"]["component_count"], 1)
        self.assertEqual(result["mesh_quality"]["orientation_conflict_count"], 0)
        self.assertEqual(result["solution"]["target_distance"], 1.0)

    def test_disconnected_components_have_null_distances(self):
        request = example()
        request["mesh"]["vertices"] = [[0,0,0],[1,0,0],[0,1,0],[3,0,0],[4,0,0],[3,1,0]]
        request["mesh"]["triangles"] = [[0,1,2],[3,4,5]]
        request["target_vertex"] = 5
        result = run(reseal(request))
        self.assertEqual(result["solution"]["vertex_distances"], [0.0,1.0,1.0,None,None,None])
        self.assertFalse(result["solution"]["reachable"])
        self.assertEqual(result["solution"]["target_path"], [])
        self.assertIsNone(result["bounds"]["target_upper_bound"])
        self.assertIsNone(result["bounds"]["target_gap"])
        self.assertIn("disconnected", result["mesh_quality"]["flags"])

    def test_refinement_measures_persistent_bias_and_one_improvement(self):
        study = runpy.run_path(str(ROOT / "examples/refinement_study.py"))["study"]()
        self.assertEqual([v["mesh_quality"]["vertex_count"] for v in study["uniform_anti_diagonal"]], [4,9,25,81])
        for row in study["uniform_anti_diagonal"]:
            self.assertEqual(row["solution"]["target_distance"], 2.0)
            self.assertAlmostEqual(row["bounds"]["target_gap"], 2-math.sqrt(2))
        coarse, fine = study["aligned_midpoint_refinement"]
        self.assertEqual(coarse["solution"]["target_distance"], 2)
        self.assertAlmostEqual(fine["solution"]["target_distance"], math.sqrt(2))
        self.assertEqual(fine["bounds"]["target_gap"], 0.0)

    def test_edge_relaxation_and_reported_path_consistency(self):
        request = runpy.run_path(str(ROOT / "examples/refinement_study.py"))["grid_request"](8)
        result = run(request)
        points = request["mesh"]["vertices"]
        distances = result["solution"]["vertex_distances"]
        for a,b,c in request["mesh"]["triangles"]:
            for i,j in ((a,b),(b,c),(c,a)):
                self.assertLessEqual(abs(distances[i]-distances[j]), math.dist(points[i],points[j])+1e-12)
        path = result["solution"]["target_path"]
        self.assertAlmostEqual(sum(math.dist(points[a],points[b]) for a,b in zip(path,path[1:])), result["solution"]["target_distance"])

    def test_deterministic_retention_and_content_identities(self):
        request = example(); saved = deepcopy(request)
        result = run(request)
        self.assertEqual(result, run(request))
        self.assertEqual(request, saved)
        self.assertEqual(canonical(result["request"]), canonical(request))
        self.assertEqual(result["request_digest"], digest(request))
        self.assertEqual(result["artifact_digest"], digest({k:v for k,v in result.items() if k != "artifact_digest"}))
        request["mesh"]["vertices"][0][0] = 0.0
        reseal(request)
        self.assertNotEqual(run(request)["request_digest"], result["request_digest"])
        result["request"]["mesh"]["vertices"][0][0] = 99
        self.assertEqual(saved["mesh"]["vertices"][0][0], 0)

    def test_orientation_is_flagged_without_changing_metric(self):
        request = example()
        request["mesh"]["triangles"][1].reverse()
        result = run(reseal(request))
        self.assertEqual(result["mesh_quality"]["orientation_conflict_count"], 1)
        self.assertEqual(result["solution"]["target_distance"], 2.0)


class RefusalTests(unittest.TestCase):
    def test_exact_collinearity_is_refused_at_zero_quality_threshold(self):
        request = example()
        request["settings"]["minimum_triangle_quality"] = 0
        request["mesh"]["triangles"] = [[0, 1, 2]]
        # Normalizing this exact integer geometry previously created a positive
        # cross-product residual of about 1.55e-17 and admitted a zero-area face.
        for scale in (1.0, 2.0 ** -100, 2.0 ** 10):
            with self.subTest(scale=scale):
                request["mesh"]["vertices"] = [[scale*x for x in row]
                    for row in [[0, 0, 0], [1, 3, 7], [3, 9, 21]]]
                with self.assertRaisesRegex(ValueError, "degenerate"):
                    run(reseal(request))

    def test_quality_defects(self):
        cases = {
            "duplicate": ([[0,0,0],[1,0,0],[0,1,0]], [[0,1,2],[2,1,0]]),
            "degenerate": ([[0,0,0],[1,0,0],[2,0,0]], [[0,1,2]]),
            "nonmanifold edge": ([[0,0,0],[1,0,0],[0,1,0],[0,-1,0],[0,0,1]], [[0,1,2],[1,0,3],[0,1,4]]),
            "nonmanifold vertex": ([[0,0,0],[1,0,0],[0,1,0],[-1,0,0],[0,-1,0]], [[0,1,2],[0,3,4]]),
            "isolated": ([[0,0,0],[1,0,0],[0,1,0],[2,2,2]], [[0,1,2]]),
            "coincident": ([[0,0,0],[1,0,0],[0,0,0]], [[0,1,2]]),
        }
        for name,(vertices,triangles) in cases.items():
            with self.subTest(name=name):
                request = example(); request["mesh"].update(vertices=vertices,triangles=triangles)
                with self.assertRaisesRegex(ValueError, name): run(reseal(request))

    def test_explicit_quality_threshold_is_enforced(self):
        request = example(); request["mesh"]["vertices"] = [[0,0,0],[1,0,0],[1,1e-8,0]]
        request["mesh"]["triangles"] = [[0,1,2]]
        request["settings"]["minimum_triangle_quality"] = 1e-6
        with self.assertRaisesRegex(ValueError, "threshold"): run(reseal(request))

    def test_malformed_types_budgets_and_claims(self):
        mutations = [lambda r:r.update(source_vertex=True), lambda r:r.update(target_vertex=99),
            lambda r:r["mesh"]["vertices"][0].__setitem__(0, float("nan")),
            lambda r:r["mesh"]["vertices"][0].__setitem__(0, True),
            lambda r:r["mesh"]["triangles"][0].__setitem__(0, -1),
            lambda r:r["mesh"]["triangles"][0].__setitem__(0, 1),
            lambda r:r["settings"].update(algorithm="continuous"),
            lambda r:r["settings"].update(distance_absolute_tolerance=True),
            lambda r:r["tolerance_budget"].update(calibration="measured"),
            lambda r:r["mesh"].update(mesh_digest="sha256:"+"0"*64),
            lambda r:r["mesh"].update(units="degree"),lambda r:r.update(extra="unsupported"),
            lambda r:r["mesh"].update(vertices=[[0,0,0]]*257),lambda r:r["mesh"].update(triangles=[[0,1,2]]*513)]
        for mutation in mutations:
            request = example(); mutation(request)
            # Reseal valid JSON alterations to test validators beyond digest checks.
            if request["mesh"]["mesh_digest"] != "sha256:"+"0"*64:
                try: reseal(request)
                except ValueError: pass
            with self.subTest(request=request):
                with self.assertRaises(ValueError): validate_request(request)

    def test_cli_finite_json_and_bounded_input(self):
        for raw in (b'{"schema":1,"schema":2}',b'{"n":NaN}',b'{"n":1e999}',b'[]',b'x'*131073,b'\xff'):
            with self.subTest(raw=raw[:30]):
                response = subprocess.run([sys.executable,"-m","intrinsic_surface_geodesics"],input=raw,capture_output=True)
                self.assertEqual(response.returncode,2)
                self.assertEqual(response.stdout,b'')
                self.assertEqual(json.loads(response.stderr)["schema"],"isgt.refusal.v1")
        response = subprocess.run([sys.executable,"-m","intrinsic_surface_geodesics"],input=canonical(example()),capture_output=True,check=True)
        self.assertEqual(json.loads(response.stdout),run(example()))


if __name__ == "__main__":
    unittest.main()
