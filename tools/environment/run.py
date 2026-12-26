#!/usr/bin/env python3
"""Run a Windows source file using the selected, pinned WSL runtime."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def main():
    runtime, windows_file, *arguments = sys.argv[1:]
    if windows_file.startswith('/'):
        source = Path(windows_file).resolve()
    else:
        source = Path(subprocess.check_output(['wslpath', '-u', windows_file], text=True).strip()).resolve()
    if not source.is_file():
        raise SystemExit(f'Source file does not exist: {source}')
    os.chdir(source.parent)
    env = os.environ.copy()
    # Isolate these environments from unrelated Python installations.
    env.pop('PYTHONHOME', None)
    env.pop('PYTHONPATH', None)
    if runtime in ('cpython', 'pypy'):
        command = [str(ROOT / runtime / 'bin/python'), '-X', 'int_max_str_digits=0', str(source), *arguments]
        return subprocess.call(command, env=env)
    if runtime != 'codon':
        raise SystemExit(f'Unknown runtime: {runtime}')
    config = json.loads((ROOT / 'python-config.json').read_text())
    env['CODON_PYTHON'] = config['python_library']
    env['PYTHONHOME'] = config['python_home']
    env['PYTHONPATH'] = config['site_packages']
    with tempfile.TemporaryDirectory(prefix='atcoder-codon-') as directory:
        binary = str(Path(directory) / 'main')
        result = subprocess.call([str(ROOT / 'codon/bin/codon'), 'build', '--release', '-o', binary, str(source)], env=env)
        if result:
            return result
        return subprocess.call([binary, *arguments], env=env)


if __name__ == '__main__':
    raise SystemExit(main())
