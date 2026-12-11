"""Regression for the PowerShell 5.1 native-argument quoting failure."""
import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import runtime_check

ROOT = Path(__file__).resolve().parents[1]


class RuntimeCheckTests(unittest.TestCase):
    def test_no_inline_python_in_windows_scripts(self):
        import re
        for script in (ROOT / 'scripts').glob('*.ps1'):
            self.assertIsNone(re.search(r'\s-c\s+[\'"]', script.read_text(encoding='utf-8-sig')), str(script))
        common = (ROOT / 'scripts/windows-common.ps1').read_text(encoding='utf-8-sig')
        self.assertIn('install_recovery.py', common)
        self.assertIn('runtime_check.py', common)

    def test_real_imports_from_directory_with_spaces(self):
        with tempfile.TemporaryDirectory(prefix='MMC path with spaces ') as td:
            for name in ('runtime_check.py', 'runtime_policy.py'):
                shutil.copy2(ROOT / 'app' / name, td)
            result = subprocess.run([sys.executable, str(Path(td)/'runtime_check.py'), 'runtime'], capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), 'Runtime imports OK')

    def test_base_and_executable(self):
        for mode in ('base', 'executable'):
            result = subprocess.run([sys.executable, str(ROOT/'app/runtime_check.py'), mode], capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            if mode == 'executable': self.assertEqual(Path(result.stdout.strip()).resolve(), Path(sys.executable).resolve())

    def test_missing_dependency_fails_closed(self):
        with patch.object(runtime_check, 'probe', return_value=True), patch.object(runtime_check.importlib, 'import_module', side_effect=ImportError('missing')), contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(runtime_check.main(['runtime']), 1)
            self.assertIn('numpy', err.getvalue())
            self.assertNotIn('Runtime imports OK', out.getvalue())

    def test_unsupported_runtime(self):
        with patch.object(runtime_check, 'probe', return_value=False), patch.object(runtime_check.importlib, 'import_module') as imp, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runtime_check.main(['runtime']), 1)
            imp.assert_not_called()


if __name__ == '__main__': unittest.main()
