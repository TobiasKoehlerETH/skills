#!/usr/bin/env python3
"""Run KiCad ERC/DRC and retain fresh reports. Exit 0=gate met, 1=findings, 2=tool/input failure."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def find_cli(explicit=None):
    if explicit:
        candidate = shutil.which(explicit) or explicit
        if Path(candidate).is_file():
            return str(Path(candidate).resolve())
        raise ValueError(f'KiCad CLI not found: {explicit}')
    candidate = shutil.which('kicad-cli')
    if candidate:
        return candidate
    for candidate in (
        r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe',
        r'C:\Program Files\KiCad\9.0\bin\kicad-cli.exe',
        '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli',
        '/usr/bin/kicad-cli',
    ):
        if Path(candidate).is_file():
            return candidate
    raise ValueError('kicad-cli is unavailable; supply --cli or configure PATH.')


def require_list(data, key):
    value = data.get(key)
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError(f'Invalid or missing report array: {key}')
    return value


def parse_report(kind, data, warnings_as_errors=False):
    if not isinstance(data, dict):
        raise ValueError('Report must be a JSON object.')
    if kind == 'erc':
        sheets = require_list(data, 'sheets')
        if not sheets:
            raise ValueError('ERC report has no sheets; completeness is unknown.')
        violations = [item for sheet in sheets for item in require_list(sheet, 'violations')]
        unconnected, parity = [], []
    elif kind == 'drc':
        violations = require_list(data, 'violations')
        unconnected = require_list(data, 'unconnected_items')
        # KiCad 10 uses schematic_parity. Accept the alternate spelling only
        # when explicitly present; never silently default a missing group to [].
        key = 'schematic_parity' if 'schematic_parity' in data else 'schematic_parity_issues'
        parity = require_list(data, key)
    else:
        raise ValueError(f'Unknown report kind: {kind}')
    counts = Counter()
    for item in violations:
        severity = item.get('severity')
        if severity not in {'error', 'warning', 'exclusion', 'excluded', 'ignore'}:
            raise ValueError(f'Unknown violation severity: {severity!r}')
        counts[severity] += 1
    exclusions = sum(counts[key] for key in ('exclusion', 'excluded', 'ignore'))
    failed = bool(counts['error'] or unconnected or parity or
                  (warnings_as_errors and counts['warning']))
    return {
        'status': 'findings' if failed else 'gate_met',
        'errors': counts['error'], 'warnings': counts['warning'],
        'exclusions': exclusions, 'unconnected_items': len(unconnected),
        'schematic_parity_findings': len(parity),
        'ignored_checks': data.get('ignored_checks', []),
        'violations': violations, 'unconnected_details': unconnected,
        'schematic_parity_details': parity,
        'limitations': ['Configured native checks only; not electrical, thermal, EMC, safety, or production certification.',
                        'Review warning, exclusion, and disabled-check coverage separately.'],
    }


def run_check(cli, kind, input_path, destination, warnings_as_errors=False, timeout=300):
    source = Path(input_path).resolve(strict=True)
    if not source.is_file():
        raise ValueError(f'Input is not a file: {source}')
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f'{kind}-', dir=destination) as scratch:
        report = Path(scratch) / 'native.json'
        command = [cli, 'sch' if kind == 'erc' else 'pcb', kind, '--format', 'json']
        if kind == 'drc':
            command += ['--schematic-parity', '--refill-zones']
        command += ['--output', str(report), str(source)]
        process = subprocess.run(command, capture_output=True, text=True,
                                 encoding='utf-8', errors='replace', timeout=timeout)
        (destination / f'{kind}.stdout.txt').write_text(process.stdout, encoding='utf-8')
        (destination / f'{kind}.stderr.txt').write_text(process.stderr, encoding='utf-8')
        if process.returncode != 0:
            if report.exists():
                shutil.copy2(report, destination / f'{kind}.unverified.json')
            raise ValueError(f'{kind.upper()} tool exited {process.returncode}; see retained logs.')
        if not report.is_file():
            raise ValueError(f'{kind.upper()} produced no fresh report.')
        retained = destination / f'{kind}.json'
        shutil.copy2(report, retained)
        diagnostics = process.stdout + '\n' + process.stderr
        if kind == 'drc' and re.search(
                r'failed to fetch schematic netlist|schematic parity tests require',
                diagnostics, re.IGNORECASE):
            raise ValueError('Schematic parity could not run despite a zero CLI exit; see retained logs/report.')
        data = json.loads(report.read_text(encoding='utf-8-sig'))
        result = parse_report(kind, data, warnings_as_errors)
    if hashlib.sha256(source.read_bytes()).hexdigest() != before:
        raise ValueError(f'Input changed during {kind.upper()}; rerun against a stable snapshot.')
    result.update(input=str(source), input_sha256=before, report=str(retained),
                  kicad_version=data.get('kicad_version'), command=command)
    return result


def positive_seconds(value):
    seconds = int(value)
    if seconds <= 0:
        raise argparse.ArgumentTypeError('Timeout must be positive.')
    return seconds


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pcb', help='Board path; zones are refilled in memory, not saved.')
    parser.add_argument('--sch', help='Root schematic path, including its child sheets.')
    parser.add_argument('--cli', help='Explicit kicad-cli executable.')
    parser.add_argument('--out', required=True, help='Parent directory for a unique report set.')
    parser.add_argument('--warnings-as-errors', action='store_true')
    parser.add_argument('--timeout', type=positive_seconds, default=300)
    args = parser.parse_args()
    if not args.pcb and not args.sch:
        parser.error('Provide --pcb, --sch, or both.')
    results, errors, run_dir = {}, {}, None
    try:
        cli = find_cli(args.cli)
        parent = Path(args.out).resolve()
        parent.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        run_dir = Path(tempfile.mkdtemp(prefix=f'kicad-checks-{stamp}-', dir=parent))
        for kind, path in (('erc', args.sch), ('drc', args.pcb)):
            if path:
                try:
                    results[kind] = run_check(cli, kind, path, run_dir,
                                              args.warnings_as_errors, args.timeout)
                except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
                    errors[kind] = str(exc)
    except (OSError, ValueError) as exc:
        errors['setup'] = str(exc)
    code = 2 if errors else 1 if any(r['status'] == 'findings' for r in results.values()) else 0
    summary = {'status': 'tool_error' if errors else 'findings' if code else 'gate_met',
               'results': results, 'errors': errors,
               'report_directory': str(run_dir) if run_dir else None}
    if run_dir:
        (run_dir / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
