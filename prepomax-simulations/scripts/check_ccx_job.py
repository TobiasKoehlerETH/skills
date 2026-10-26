"""Read-only CalculiX completion audit; does not establish physical validity."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path


def audit(stem, log_path, expected_steps=None, expected_frames=None, expected_time=None, required_fields=('DISP',)):
    problems = []
    paths = {ext: Path(str(stem) + '.' + ext) for ext in ('inp', 'sta', 'frd')}
    for label, path in {**paths, 'log': log_path}.items():
        if not path.is_file() or path.stat().st_size == 0:
            problems.append(f'Missing or empty {label}: {path}')
    log = log_path.read_text(encoding='utf-8', errors='replace') if log_path.is_file() else ''
    finished = 'Job finished' in log
    if not finished:
        problems.append('Solver log has no Job finished marker.')
    errors = re.findall(r'^\s*\*ERROR[^\r\n]*', log, re.MULTILINE | re.IGNORECASE)
    if errors:
        problems.append('Solver log contains error markers.')
    steps = []
    if paths['sta'].is_file():
        for line in paths['sta'].read_text(encoding='utf-8', errors='replace').splitlines():
            tokens = line.split()
            if len(tokens) >= 7 and all(t.isdigit() for t in tokens[:4]):
                try:
                    steps.append({'step': int(tokens[0]), 'increment': int(tokens[1]),
                                  'attempt': int(tokens[2]), 'iterations': int(tokens[3]),
                                  'total_time': float(tokens[4].replace('D', 'E')),
                                  'step_time': float(tokens[5].replace('D', 'E'))})
                except ValueError:
                    problems.append('Could not parse a numeric status row.')
    final = steps[-1] if steps else None
    if final is None:
        problems.append('No completed status rows found.')
    if expected_steps is not None and (final is None or final['step'] != expected_steps):
        problems.append(f'Expected final step {expected_steps}; found {final["step"] if final else None}.')
    if expected_time is not None and (final is None or abs(final['total_time'] - expected_time) > 1e-6 * max(1, abs(expected_time))):
        problems.append(f'Expected final total time {expected_time}; found {final["total_time"] if final else None}.')
    # Count completed blocks, not headers in a partially written FRD.
    counts = {'DISP': 0, 'STRESS': 0, 'FORC': 0}
    field, data_rows = None, 0
    if paths['frd'].is_file():
        with paths['frd'].open('rb') as stream:
            for line in stream:
                if line.startswith(b' -4'):
                    parts = line.split()
                    field = parts[1].decode('ascii', errors='replace') if len(parts) > 1 else None
                    data_rows = 0
                elif line.startswith(b' -1') and field in counts:
                    data_rows += 1
                elif line.startswith(b' -3'):
                    if field in counts and data_rows:
                        counts[field] += 1
                    field, data_rows = None, 0
    if not counts['DISP']:
        problems.append('No complete displacement blocks found in FRD.')
    if expected_frames is not None and counts['DISP'] != expected_frames:
        problems.append(f'Expected {expected_frames} displacement frames; found {counts["DISP"]}.')
    for required in required_fields:
        target = expected_frames if expected_frames is not None else counts['DISP']
        if counts[required] == 0 or counts[required] != target:
            problems.append(f'Required field {required} has {counts[required]} complete blocks; expected {target}.')
    elapsed = re.findall(r'Total CalculiX Time:\s*([0-9.eE+-]+)', log)
    return {'job_stem': str(stem.resolve()), 'completion_checks_passed': not problems,
            'job_finished_marker': finished, 'solver_error_lines': errors,
            'solver_warning_count': len(re.findall(r'^\s*\*WARNING', log, re.MULTILINE | re.IGNORECASE)),
            'final_status': final, 'complete_field_blocks': counts,
            'reported_solver_seconds': float(elapsed[-1]) if elapsed else None,
            'problems': problems,
            'scope': 'Completion evidence only. Check run provenance, equilibrium, contact, geometry, materials and mesh sensitivity separately.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job_stem', type=Path, help='Job path without .inp/.frd extension.')
    parser.add_argument('--log', type=Path, help='Defaults to solver.log beside the job.')
    parser.add_argument('--expected-steps', type=int)
    parser.add_argument('--expected-frames', type=int)
    parser.add_argument('--expected-final-time', type=float)
    parser.add_argument('--require-fields', nargs='+', choices=['DISP','STRESS','FORC'], default=['DISP'],
                        help='Fields that must have the expected frame count; default DISP.')
    args = parser.parse_args()
    result = audit(args.job_stem, args.log or args.job_stem.parent / 'solver.log',
                   args.expected_steps, args.expected_frames, args.expected_final_time, args.require_fields)
    print(json.dumps(result, indent=2))
    return 0 if result['completion_checks_passed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
