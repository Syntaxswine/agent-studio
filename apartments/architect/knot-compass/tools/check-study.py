"""Reproduce the nine exact certificates in an owned disposable copy."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile


CERTIFICATES = (
    ('frame-regularity', 'crlf-to-lf'),
    ('reflection-identity', 'crlf-to-lf'),
    ('reflection-root-count', 'crlf-to-lf'),
    ('reflection-height-bounds', 'crlf-to-lf'),
    ('cusp-height', 'crlf-to-lf'),
    ('cusp-spacing-certificate', 'crlf-to-lf'),
    ('height-extrema', 'exact-bytes'),
    ('closing-band', 'exact-bytes'),
    ('transversality', 'exact-bytes'),
)
PROFILE = 'knot-compass-exact-reproduction-v1'


def digest(value):
    return hashlib.sha256(value).hexdigest()


def compared(value, policy):
    return value.replace(b'\r\n', b'\n') if policy == 'crlf-to-lf' else value


def run_suite(study, timeout_seconds=30.0):
    """Run trusted local scripts; this does not verify the written arguments."""
    if not isinstance(timeout_seconds, (int, float)) or not math.isfinite(timeout_seconds) or not 0.05 <= timeout_seconds <= 120:
        raise ValueError('Timeout must be between 0.05 and 120 seconds per certificate.')
    study = Path(study).resolve(strict=True)
    inputs = {}
    for name, unused in CERTIFICATES:
        for suffix in ('.py', '.json'):
            path = study / (name + suffix)
            if path.is_symlink() or not path.is_file() or path.resolve().parent != study:
                raise ValueError('Required regular study input: ' + path.name)
            inputs[path.name] = path.read_bytes()
    rows = []
    with tempfile.TemporaryDirectory(prefix='knot-compass-check-') as temporary:
        owned = Path(temporary).resolve(strict=True)
        work = owned / 'study'
        work.mkdir()
        assert not owned.is_symlink() and work.resolve().parent == owned
        for name, value in inputs.items():
            (work / name).write_bytes(value)
        for name, policy in CERTIFICATES:
            source, output = name + '.py', name + '.json'
            row = {'source': source, 'output': output, 'comparison': policy}
            # The expected result is retained in memory, not accepted as a fresh
            # calculation merely because an empty script exits successfully.
            target = work / output
            assert target.resolve().parent == work
            target.unlink()
            try:
                result = subprocess.run(
                    [sys.executable, '-I', '-B', source], cwd=work,
                    stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                    timeout=timeout_seconds, check=False,
                )
            except subprocess.TimeoutExpired:
                row['status'] = 'timeout'
            else:
                row['exitCode'] = result.returncode
                if result.returncode:
                    row['status'] = 'certificate-failed'
                    detail = result.stderr.decode('utf-8', errors='replace')
                    row['detail'] = detail.replace(str(work), '<disposable-study>')[-2000:]
                elif (work / output).is_symlink() or not (work / output).is_file():
                    row['status'] = 'output-missing'
                else:
                    generated = (work / output).read_bytes()
                    expected = inputs[output]
                    row.update(expectedSHA256=digest(expected), generatedSHA256=digest(generated),
                               comparedSHA256=digest(compared(generated, policy)))
                    row['status'] = 'matched' if compared(generated, policy) == compared(expected, policy) else 'output-mismatch'
            rows.append(row)
            if row['status'] != 'matched':
                break
        # A later dependency replay must not invalidate an earlier match.
        if len(rows) == len(CERTIFICATES) and all(r['status'] == 'matched' for r in rows):
            for row in rows:
                output = work / row['output']
                if output.is_symlink() or not output.is_file():
                    row['status'] = 'dependency-output-drift'
                elif compared(output.read_bytes(), row['comparison']) != compared(inputs[row['output']], row['comparison']):
                    row['status'] = 'dependency-output-drift'
    unchanged = all(
        not (study / name).is_symlink() and (study / name).is_file()
        and (study / name).read_bytes() == value
        for name, value in inputs.items()
    )
    for name, policy in CERTIFICATES[len(rows):]:
        rows.append({'source': name + '.py', 'output': name + '.json',
                     'comparison': policy, 'status': 'not-run'})
    passed = unchanged and all(row['status'] == 'matched' for row in rows)
    return {
        'schemaVersion': 1, 'profile': PROFILE,
        'scope': 'Exact certificate reproduction; continuous arguments remain in the notes.',
        'python': sys.version.split()[0], 'timeoutSecondsPerCertificate': timeout_seconds,
        'checkerSHA256': digest(Path(__file__).read_bytes()),
        'inputs': [{'path': name, 'bytes': len(value), 'sha256': digest(value)}
                   for name, value in sorted(inputs.items())],
        'certificates': rows, 'passed': passed, 'sourceInputsUnchanged': unchanged,
        'numericalIntegrationErrorCertified': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeout-seconds', type=float, default=30.0,
                        help='Per-certificate deadline, 0.05 to 120 seconds (default: 30).')
    args = parser.parse_args()
    try:
        report = run_suite(Path(__file__).resolve().parent.parent, args.timeout_seconds)
    except (OSError, ValueError) as error:
        report = {'schemaVersion': 1, 'profile': PROFILE, 'passed': False,
                  'error': str(error), 'numericalIntegrationErrorCertified': False}
    sys.stdout.write(json.dumps(report, indent=2) + '\n')
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
