"""Regression tests for native-report failures that must not look like a clean board."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('quality', ROOT / 'scripts/run_quality_gates.py')
quality = importlib.util.module_from_spec(spec)
spec.loader.exec_module(quality)


class NativeReportTests(unittest.TestCase):
    def test_error_in_later_erc_sheet_is_not_missed(self):
        report = {'sheets': [{'violations': []}, {'violations': [
            {'severity': 'error', 'description': 'Undriven power pin in child sheet'}]}]}
        result = quality.parse_report('erc', report)
        self.assertEqual(result['status'], 'findings')
        self.assertEqual(result['errors'], 1)

    def test_kicad_10_parity_key_and_unconnected_items_block_gate(self):
        for field in ('schematic_parity', 'unconnected_items'):
            with self.subTest(field=field):
                report = {'violations': [], 'unconnected_items': [], 'schematic_parity': []}
                report[field] = [{'description': 'Needs repair'}]
                self.assertEqual(quality.parse_report('drc', report)['status'], 'findings')

    def test_missing_report_groups_and_unknown_severity_are_errors(self):
        for report in ({}, {'violations': []},
                       {'violations': [{'severity': 'new-unknown-type'}],
                        'unconnected_items': [], 'schematic_parity': []}):
            with self.subTest(report=report), self.assertRaises(ValueError):
                quality.parse_report('drc', report)

    def test_warnings_are_visible_and_optionally_block(self):
        report = {'sheets': [{'violations': [{'severity': 'warning'}]}]}
        self.assertEqual(quality.parse_report('erc', report)['warnings'], 1)
        self.assertEqual(quality.parse_report('erc', report)['status'], 'gate_met')
        self.assertEqual(quality.parse_report('erc', report, True)['status'], 'findings')

    def test_failed_process_cannot_reuse_an_old_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            board = path / 'board.kicad_pcb'
            board.write_text('fixture', encoding='utf-8')
            (path / 'drc.json').write_text(json.dumps({
                'violations': [], 'unconnected_items': [], 'schematic_parity': []}), encoding='utf-8')
            result = subprocess.CompletedProcess([], 1, '', 'Failed to read project')
            with patch.object(quality.subprocess, 'run', return_value=result):
                with self.assertRaisesRegex(ValueError, 'exited 1'):
                    quality.run_check('mock-cli', 'drc', board, path)

    def test_zero_exit_without_fresh_report_is_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            board = path / 'board.kicad_pcb'
            board.write_text('fixture', encoding='utf-8')
            result = subprocess.CompletedProcess([], 0, '', '')
            with patch.object(quality.subprocess, 'run', return_value=result):
                with self.assertRaisesRegex(ValueError, 'no fresh report'):
                    quality.run_check('mock-cli', 'drc', board, path)

    def test_skipped_parity_with_zero_tool_exit_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            board = path / 'board.kicad_pcb'
            board.write_text('fixture', encoding='utf-8')
            def execute(command, **kwargs):
                target = Path(command[command.index('--output') + 1])
                target.write_text(json.dumps({'violations': [], 'unconnected_items': [],
                                              'schematic_parity': []}), encoding='utf-8')
                return subprocess.CompletedProcess(command, 0,
                    'Failed to fetch schematic netlist for parity tests.', '')
            with patch.object(quality.subprocess, 'run', side_effect=execute):
                with self.assertRaisesRegex(ValueError, 'parity could not run'):
                    quality.run_check('mock-cli', 'drc', board, path)

    def test_report_is_retained_and_input_is_not_saved(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            board = path / 'board.kicad_pcb'
            board.write_text('fixture', encoding='utf-8')
            def execute(command, **kwargs):
                self.assertNotIn('--save-board', command)
                target = Path(command[command.index('--output') + 1])
                target.write_text(json.dumps({'violations': [], 'unconnected_items': [],
                                              'schematic_parity': []}), encoding='utf-8')
                return subprocess.CompletedProcess(command, 0, '', '')
            with patch.object(quality.subprocess, 'run', side_effect=execute):
                result = quality.run_check('mock-cli', 'drc', board, path)
            self.assertEqual(result['status'], 'gate_met')
            self.assertTrue(Path(result['report']).is_file())
            self.assertEqual(board.read_text(encoding='utf-8'), 'fixture')

    def test_board_change_during_check_invalidates_result(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            board = path / 'board.kicad_pcb'
            board.write_text('before', encoding='utf-8')
            def execute(command, **kwargs):
                target = Path(command[command.index('--output') + 1])
                target.write_text(json.dumps({'violations': [], 'unconnected_items': [],
                                              'schematic_parity': []}), encoding='utf-8')
                board.write_text('after', encoding='utf-8')
                return subprocess.CompletedProcess(command, 0, '', '')
            with patch.object(quality.subprocess, 'run', side_effect=execute):
                with self.assertRaisesRegex(ValueError, 'Input changed'):
                    quality.run_check('mock-cli', 'drc', board, path)


if __name__ == '__main__':
    unittest.main()
