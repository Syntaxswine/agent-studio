"""Small failure-path tests for the runner; real certificates are checked separately."""
from pathlib import Path
import importlib.util
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('compass_checker', Path(__file__).with_name('check-study.py'))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class CheckerTests(unittest.TestCase):
    def fixture(self, root):
        for name, policy in checker.CERTIFICATES:
            output = name + '.json'
            (root / output).write_bytes(b'{}\n')
            (root / (name + '.py')).write_text(
                'from pathlib import Path\nPath(' + repr(output) + ').write_bytes(b\'{}\\n\')\n',
                encoding='utf-8', newline='\n',
            )

    def test_matching_copy_is_quiet_and_source_is_unchanged(self):
        with tempfile.TemporaryDirectory(prefix='compass-checker-test-') as folder:
            root = Path(folder).resolve()
            self.fixture(root)
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            result = checker.run_suite(root, 5)
            self.assertTrue(result['passed'])
            self.assertEqual(len(result['certificates']), 9)
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})
            self.assertTrue(result['sourceInputsUnchanged'])
            self.assertFalse(result['numericalIntegrationErrorCertified'])

    def test_certificate_failure_stops_later_dependencies(self):
        with tempfile.TemporaryDirectory(prefix='compass-checker-test-') as folder:
            root = Path(folder).resolve(); self.fixture(root)
            (root / 'frame-regularity.py').write_text('raise AssertionError("test-only failure")\n', encoding='utf-8')
            result = checker.run_suite(root, 5)
            self.assertFalse(result['passed'])
            self.assertEqual(result['certificates'][0]['status'], 'certificate-failed')
            self.assertTrue(all(r['status'] == 'not-run' for r in result['certificates'][1:]))
            self.assertTrue(result['sourceInputsUnchanged'])

    def test_changed_expected_result_is_a_mismatch(self):
        with tempfile.TemporaryDirectory(prefix='compass-checker-test-') as folder:
            root = Path(folder).resolve(); self.fixture(root)
            (root / 'frame-regularity.json').write_bytes(b'{"changed":true}\n')
            result = checker.run_suite(root, 5)
            self.assertFalse(result['passed'])
            self.assertEqual(result['certificates'][0]['status'], 'output-mismatch')
            self.assertEqual((root / 'frame-regularity.json').read_bytes(), b'{"changed":true}\n')

    def test_successful_noop_does_not_reuse_the_copied_expected_result(self):
        with tempfile.TemporaryDirectory(prefix='compass-checker-test-') as folder:
            root = Path(folder).resolve(); self.fixture(root)
            (root / 'frame-regularity.py').write_text('# No result was recomputed.\n', encoding='utf-8')
            result = checker.run_suite(root, 5)
            self.assertFalse(result['passed'])
            self.assertEqual(result['certificates'][0]['status'], 'output-missing')
            self.assertTrue(result['sourceInputsUnchanged'])

    def test_later_dependency_replay_must_preserve_the_earlier_result(self):
        with tempfile.TemporaryDirectory(prefix='compass-checker-test-') as folder:
            root = Path(folder).resolve(); self.fixture(root)
            last = root / 'transversality.py'
            last.write_text(last.read_text() + 'Path("frame-regularity.json").write_bytes(b"changed")\n', encoding='utf-8')
            result = checker.run_suite(root, 5)
            self.assertFalse(result['passed'])
            self.assertEqual(result['certificates'][0]['status'], 'dependency-output-drift')
            self.assertTrue(result['sourceInputsUnchanged'])

    def test_only_declared_legacy_results_allow_crlf_normalization(self):
        with tempfile.TemporaryDirectory(prefix='compass-checker-test-') as folder:
            root = Path(folder).resolve(); self.fixture(root)
            (root / 'frame-regularity.py').write_text(
                'from pathlib import Path\nPath("frame-regularity.json").write_bytes(b\'{}\\r\\n\')\n', encoding='utf-8')
            self.assertTrue(checker.run_suite(root, 5)['passed'])
            (root / 'height-extrema.py').write_text(
                'from pathlib import Path\nPath("height-extrema.json").write_bytes(b\'{}\\r\\n\')\n', encoding='utf-8')
            result = checker.run_suite(root, 5)
            self.assertFalse(result['passed'])
            self.assertEqual(result['certificates'][6]['status'], 'output-mismatch')

    def test_timeout_and_missing_input_refuse_without_source_writes(self):
        with tempfile.TemporaryDirectory(prefix='compass-checker-test-') as folder:
            root = Path(folder).resolve(); self.fixture(root)
            (root / 'frame-regularity.py').write_text('import time\ntime.sleep(1)\n', encoding='utf-8')
            result = checker.run_suite(root, .05)
            self.assertFalse(result['passed'])
            self.assertEqual(result['certificates'][0]['status'], 'timeout')
            self.assertTrue(result['sourceInputsUnchanged'])
            (root / 'frame-regularity.json').unlink()
            with self.assertRaises(ValueError):
                checker.run_suite(root, 5)


if __name__ == '__main__':
    unittest.main()
