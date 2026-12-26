"""Verify path handling, stdin, cwd, selected runtime and failure exit codes."""
from pathlib import Path
import os
import subprocess
import tempfile

launcher = Path(os.environ['LOCALAPPDATA']) / 'AtCoderPython/run.ps1'


def run(source, runtime, data=''):
    return subprocess.run(['powershell.exe', '-NoProfile', '-File', str(launcher),
                           '-SourceFile', str(source), '-Runtime', runtime],
                          input=data, capture_output=True, encoding='utf-8', timeout=60)


with tempfile.TemporaryDirectory(prefix='日本語 spaces ', dir=Path(__file__).parent) as directory:
    root = Path(directory).resolve()
    source = root / '日本語 sample.py'
    source.write_text("print('日本語', int(input()) + 1)\n", encoding='utf-8')
    for runtime in ('cpython', 'pypy', 'codon'):
        result = run(source, runtime, '41\n')
        assert result.returncode == 0, (runtime, result.stderr)
        assert result.stdout.strip() == '日本語 42', (runtime, result.stdout)
    (root / 'fixture.txt').write_text('relative file OK', encoding='utf-8')
    source.write_text("print(open('fixture.txt').read())\nraise SystemExit(7)\n", encoding='utf-8')
    for runtime in ('cpython', 'pypy'):
        result = run(source, runtime)
        assert result.returncode == 7, (runtime, result.returncode, result.stderr)
        assert result.stdout.strip() == 'relative file OK'
    source.write_text('this is invalid syntax !!!\n', encoding='utf-8')
    result = run(source, 'codon')
    assert result.returncode != 0 and not result.stdout.strip(), result
print('PASS: Unicode/space paths, stdin, Unicode output, cwd, exit codes, compiler failure')
