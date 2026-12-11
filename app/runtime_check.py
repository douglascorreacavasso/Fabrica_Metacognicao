"""File-based preflight: never pass embedded Python source through Windows shells."""
from __future__ import annotations
import argparse
import importlib
import sys
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError
from runtime_policy import probe

BASE_MODULES = ('tkinter', 'venv', 'ensurepip')
RUNTIME_MODULES = ('numpy', 'PIL.Image', 'soundfile', 'cv2', 'tkinter')


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=('base', 'executable', 'runtime', 'build'))
    args = p.parse_args(argv)
    if not probe():
        print('Unsupported CPython architecture/version.', file=sys.stderr)
        return 1
    modules = RUNTIME_MODULES if args.mode in ('runtime', 'build') else BASE_MODULES
    for name in modules:
        try:
            importlib.import_module(name)
        except Exception as exc:
            print(f'MMC preflight failed: {name}: {exc}', file=sys.stderr)
            return 1
    if args.mode in ('runtime', 'build'):
        # pip is part of the source virtual environment; use its PEP 440 parser.
        try:
            from pip._vendor.packaging.requirements import Requirement
            app = Path(__file__).resolve().parent
            files = [app/'requirements.txt']
            # The full OpenCV wheel is a supported source-install fallback, never install both in a managed venv.
            if (app/'requirements-full.txt').is_file():
                def present(name):
                    try: version(name); return True
                    except PackageNotFoundError: return False
                headless, full = present('opencv-python-headless'), present('opencv-python')
                if headless and full and Path(sys.prefix).name.startswith('.venv-'):
                    raise ValueError('Overlapping OpenCV distributions; rebuild environment')
                if full and not headless: files = [app/'requirements-full.txt']
            if args.mode == 'build': files.append(app.parent/'packaging'/'requirements-build.txt')
            # Standalone copy of the preflight (e.g. path tests) need not have a manifest.
            for path in files:
                if not path.is_file():
                    continue
                for line in path.read_text(encoding='utf-8').splitlines():
                    line=line.strip()
                    if not line or line.startswith('#'): continue
                    req=Requirement(line)
                    if req.marker and not req.marker.evaluate(): continue
                    installed=version(req.name)
                    if not req.specifier.contains(installed, prereleases=False):
                        raise ValueError(f'{req.name} {installed} outside {req.specifier}')
        except Exception as exc:
            print(f'MMC dependency version check failed: {exc}',file=sys.stderr)
            return 1
    if args.mode == 'executable':
        print(sys.executable)
    elif args.mode == 'runtime':
        print('Runtime imports OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
