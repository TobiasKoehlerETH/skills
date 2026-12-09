"""Checker behavior for the synthetic board and the IPC-2221 formula."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "check_layout_rules.py"
BOARD = ROOT / "examples" / "synthetic-board.kicad_pcb"
RULES = ROOT / "examples" / "layout-rules.json"

spec = importlib.util.spec_from_file_location("check_layout_rules", CLI)
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def load_json(completed):
    return json.loads(completed.stdout)


class FormulaTests(unittest.TestCase):
    def test_external_3a_matches_published_rounding(self):
        result = rules.ipc2221_width(3, 10, 35, True)
        self.assertAlmostEqual(result["width_mm"], 1.367032, places=5)
        self.assertAlmostEqual(result["area_mil2"], 74.161642, places=4)
        self.assertFalse(result["outside_chart_range"])
        self.assertEqual(result["k"], 0.048)

    def test_internal_constant_is_wider_than_external(self):
        external = rules.ipc2221_width(1, 10, 35, True)
        internal = rules.ipc2221_width(1, 10, 35, False)
        self.assertGreater(internal["width_mm"], external["width_mm"] * 2)

    def test_published_100_mil_external_current(self):
        current = rules.current_from_area_mil2(100 * 1.378, 10, True)
        self.assertAlmostEqual(current, 4.701, places=2)

    def test_locked_flag_accepts_the_bare_token_and_yes_no(self):
        bare = rules.parse_sexpr('(kicad_pcb (footprint "a" locked))')
        yes = rules.parse_sexpr('(kicad_pcb (footprint "a" (locked yes)))')
        no = rules.parse_sexpr('(kicad_pcb (footprint "a" (locked no)))')
        self.assertTrue(rules.is_locked(rules.direct_children(bare, "footprint")[0]))
        self.assertTrue(rules.is_locked(rules.direct_children(yes, "footprint")[0]))
        self.assertFalse(rules.is_locked(rules.direct_children(no, "footprint")[0]))

    def test_rotation_matches_kicad_y_down_frame(self):
        # Local (0, 5) at 90° lands on +X. A Y-up matrix would land on -X.
        self.assertAlmostEqual(rules.rotate_xy(0, 5, 90)[0], 5.0, places=9)
        self.assertAlmostEqual(rules.rotate_xy(0, 5, 90)[1], 0.0, places=9)

    def test_cli_reports_chart_extrapolation_without_failing_the_math(self):
        run = run_cli("ipc2221", "--current-a", "200", "--temp-rise-c", "10", "--copper-um", "35", "--external")
        self.assertEqual(run.returncode, 0, run.stderr)
        data = load_json(run)
        self.assertTrue(data["outside_chart_range"])
        self.assertGreater(data["width_mm"], 0)

    def test_cli_rejects_a_non_positive_current(self):
        run = run_cli("ipc2221", "--current-a", "0", "--temp-rise-c", "10", "--copper-um", "35", "--internal")
        self.assertEqual(run.returncode, 2, run.stdout)
        self.assertIn("error", load_json(run))


class BoardTests(unittest.TestCase):
    def write(self, directory, name, text):
        path = Path(directory) / name
        path.write_text(text, encoding="utf-8")
        return path

    def check(self, board_text=None, rules_obj=None):
        board_path = BOARD
        rules_path = RULES
        with tempfile.TemporaryDirectory() as directory:
            if board_text is not None:
                board_path = self.write(directory, "board.kicad_pcb", board_text)
            if rules_obj is not None:
                rules_path = self.write(directory, "rules.json", json.dumps(rules_obj))
            run = run_cli("check", "--board", str(board_path), "--rules", str(rules_path))
        return run, load_json(run) if run.stdout else {}

    def rules(self, **updates):
        data = json.loads(RULES.read_text(encoding="utf-8"))
        data.update(updates)
        return data

    def fails(self, data, rule):
        return [row for row in data["results"] if row["status"] == "fail" and row["rule"] == rule]

    def test_synthetic_board_passes(self):
        run, data = self.check()
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["violation_count"], 0)
        self.assertEqual(data["exceptions"], [])
        distance = next(row for row in data["results"] if row["rule"] == "decoupling_distance")
        self.assertAlmostEqual(distance["distance_mm"], 1.3, places=3)
        self.assertTrue(data["limitations"])

    def test_via_between_pin_and_capacitor_fails_order(self):
        text = BOARD.read_text(encoding="utf-8").replace("(via (at 1.9 0)", "(via (at 0.5 0)", 1)
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "decoupling_order"))
        self.assertFalse(self.fails(data, "decoupling_distance"))

    def test_narrow_track_fails_width(self):
        text = BOARD.read_text(encoding="utf-8").replace("(width 0.4)", "(width 0.1)", 1)
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "current_width"))

    def test_unlocked_block_and_unlocked_power_copper_fail(self):
        text = BOARD.read_text(encoding="utf-8").replace(
            'synthetic:ic" (layer "F.Cu") (at 0 0) locked',
            'synthetic:ic" (layer "F.Cu") (at 0 0)',
            1,
        )
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "block_locked"))

        text = BOARD.read_text(encoding="utf-8").replace(
            '(segment (start 0 0) (end 1.3 0) (width 0.4) (layer "F.Cu") (net 1 "VCC") locked)',
            '(segment (start 0 0) (end 1.3 0) (width 0.4) (layer "F.Cu") (net 1 "VCC"))',
            1,
        )
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "power_locked"))

    def test_signal_via_without_a_nearby_ground_via_fails(self):
        text = BOARD.read_text(encoding="utf-8").replace(
            '  (via (at 10.6 0) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 2 "GND"))\n',
            "",
            1,
        )
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "ground_via"))

    def test_pad_outside_the_fill_fails(self):
        text = BOARD.read_text(encoding="utf-8").replace(
            "(xy -1 -1) (xy 12 -1) (xy 12 2) (xy -1 2)",
            "(xy 9 -1) (xy 12 -1) (xy 12 2) (xy 9 2)",
            1,
        )
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "ground_plane"))

    def test_unfilled_zone_is_not_coverage(self):
        text = BOARD.read_text(encoding="utf-8").replace(
            """    (filled_polygon (layer "B.Cu")
      (pts (xy -1 -1) (xy 12 -1) (xy 12 2) (xy -1 2))
    )
""",
            "",
            1,
        )
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "ground_plane"))

    def test_external_constant_on_an_inner_track_fails(self):
        text = BOARD.read_text(encoding="utf-8").replace(
            '(segment (start 0 0) (end 1.3 0) (width 0.4) (layer "F.Cu") (net 1 "VCC") locked)',
            '(segment (start 0 0) (end 1.3 0) (width 0.4) (layer "In1.Cu") (net 1 "VCC") locked)',
            1,
        )
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "current_layer"))

    def test_zone_without_a_recorded_measurement_fails(self):
        text = BOARD.read_text(encoding="utf-8").replace(
            "(zone (net 2)",
            '(zone (net 1) (net_name "VCC") (layers "F.Cu") (filled_polygon (layer "F.Cu") (pts (xy 0 0) (xy 1 0) (xy 1 1))))\n  (zone (net 2)',
            1,
        )
        run, data = self.check(text)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "current_unmeasured"))

    def test_net_number_is_resolved_from_the_net_table(self):
        text = BOARD.read_text(encoding="utf-8")
        for code, name in (("1", "VCC"), ("2", "GND"), ("3", "SIG")):
            table = f'  (net {code} "{name}")\n'
            token = f'(net {code} "{name}")'
            text = text.replace(table, f"__TABLE_{code}__\n").replace(token, f"(net {code})")
            text = text.replace(f"__TABLE_{code}__\n", table)
        run, data = self.check(text)
        self.assertEqual(run.returncode, 0, run.stdout)

    def test_kicad10_net_name_form(self):
        text = BOARD.read_text(encoding="utf-8")
        for code, name in (("1", "VCC"), ("2", "GND"), ("3", "SIG")):
            text = text.replace(f'(net {code} "{name}")', f'(net "{name}")')
        run, data = self.check(text)
        self.assertEqual(run.returncode, 0, data.get("error", run.stdout))

    def test_rotated_pad_uses_the_kicad_transform(self):
        board = """
        (kicad_pcb (version 20240108) (generator "kicad-agent-design-synthetic")
          (net 1 "VCC")
          (net 2 "GND")
          (footprint "synthetic:ic" (layer "F.Cu") (at 0 0 90) locked
            (property "Reference" "U1" (at 0 0) (layer "F.SilkS"))
            (pad "1" smd rect (at 0 2) (size 0.4 0.4) (layers "F.Cu") (net 1 "VCC"))
            (pad "2" smd rect (at 0 3) (size 0.4 0.4) (layers "F.Cu") (net 2 "GND"))
          )
          (footprint "synthetic:cap" (layer "F.Cu") (at 2 0) locked
            (property "Reference" "C1" (at 0 0) (layer "F.SilkS"))
            (pad "1" smd rect (at 0 0) (size 0.3 0.3) (layers "F.Cu") (net 1 "VCC"))
            (pad "2" smd rect (at 0.4 0) (size 0.3 0.3) (layers "F.Cu") (net 2 "GND"))
          )
          (segment (start 2 0) (end 2.5 0) (width 0.4) (layer "F.Cu") (net 1 "VCC") locked)
          (via (at 2.5 0) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 1 "VCC") locked)
          (via (at 2.4 0.2) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 2 "GND"))
          (zone (net 2) (net_name "GND") (layers "B.Cu")
            (filled_polygon (layer "B.Cu")
              (pts (xy -1 -1) (xy 5 -1) (xy 5 5) (xy -1 5))
            )
          )
        )
        """
        spec = self.rules(decoupling_max_mm=0.05, via_after_cap_max_mm=1.0, ground_via_max_mm=1.0)
        run, data = self.check(board, spec)
        self.assertEqual(run.returncode, 0, run.stdout)
        distance = next(row for row in data["results"] if row["rule"] == "decoupling_distance")
        self.assertAlmostEqual(distance["distance_mm"], 0.0, places=3)

    def test_empty_decoupling_cannot_skip_an_ic_on_the_board(self):
        spec = self.rules(decoupling=[], decoupling_exception="D-001 no capacitors")
        run, data = self.check(rules_obj=spec)
        self.assertEqual(run.returncode, 1)
        self.assertTrue(self.fails(data, "section_decoupling"))

    def test_missing_rules_key_is_an_input_error(self):
        spec = self.rules()
        del spec["ground_nets"]
        run, data = self.check(rules_obj=spec)
        self.assertEqual(run.returncode, 2)
        self.assertIn("ground_nets", data["error"])

    def test_malformed_board_is_an_input_error(self):
        run, data = self.check("(")
        self.assertEqual(run.returncode, 2)
        self.assertIn("error", data)

    def test_tiles_put_the_far_footprint_in_the_last_column(self):
        run = run_cli("tiles", "--board", str(BOARD), "--rows", "1", "--cols", "2")
        self.assertEqual(run.returncode, 0, run.stderr)
        data = load_json(run)
        by_ref = {item["ref"]: item["col"] for item in data["footprints"]}
        self.assertEqual(by_ref["U1"], 0)
        self.assertEqual(by_ref["C1"], 0)
        self.assertEqual(by_ref["J1"], 1)

    def test_pending_lists_a_signal_net_with_no_track_and_stops_on_unlocked_power(self):
        run = run_cli("pending", "--board", str(BOARD), "--rules", str(RULES))
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertEqual(load_json(run)["autorouter_nets"], [])

        text = BOARD.read_text(encoding="utf-8").replace(
            '  (segment (start 10 0) (end 10.2 0) (width 0.2) (layer "F.Cu") (net 3 "SIG"))\n',
            "",
            1,
        )
        with tempfile.TemporaryDirectory() as directory:
            board = self.write(directory, "board.kicad_pcb", text)
            run = run_cli("pending", "--board", str(board), "--rules", str(RULES))
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertEqual(load_json(run)["autorouter_nets"], ["SIG"])

        text = BOARD.read_text(encoding="utf-8").replace(
            '(segment (start 0 0) (end 1.3 0) (width 0.4) (layer "F.Cu") (net 1 "VCC") locked)',
            '(segment (start 0 0) (end 1.3 0) (width 0.4) (layer "F.Cu") (net 1 "VCC"))',
            1,
        )
        with tempfile.TemporaryDirectory() as directory:
            board = self.write(directory, "board.kicad_pcb", text)
            run = run_cli("pending", "--board", str(board), "--rules", str(RULES))
        self.assertEqual(run.returncode, 1)
        self.assertFalse(load_json(run)["power_ready"])


if __name__ == "__main__":
    unittest.main()
