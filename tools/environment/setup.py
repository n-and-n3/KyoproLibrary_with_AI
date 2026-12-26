"""Install pinned runtimes into an isolated directory. Run on Linux x86_64."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

SOURCE = Path(__file__).resolve().parent
MANIFEST = SOURCE.parents[1] / 'environment.json'


def run(*command, **kwargs):
    print('+', ' '.join(map(str, command)), flush=True)
    return subprocess.run(list(map(str, command)), check=True, **kwargs)


def download(spec, target):
    def valid():
        return target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == spec['sha256']
    if not valid():
        temporary = target.with_suffix(target.suffix + '.part')
        run('curl', '-fL', '--retry', '3', spec['url'], '-o', temporary)
        if hashlib.sha256(temporary.read_bytes()).hexdigest() != spec['sha256']:
            raise SystemExit(f'SHA256 mismatch: {temporary}')
        temporary.replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.home() / '.local/share/atcoder-python')
    args = parser.parse_args()
    if sys.platform != 'linux' or platform.machine() not in ('x86_64', 'AMD64'):
        parser.error('Linux x86_64 is required; on Windows, use WSL Ubuntu.')
    required = ('curl', 'tar', 'git', 'gcc', 'g++', 'make')
    missing = [name for name in required if not shutil.which(name)]
    if missing:
        parser.error('Missing tools: ' + ', '.join(missing) + '. See docs/environment.md.')
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    root = args.root.expanduser().resolve()
    for directory in ('downloads', 'tools', 'runtimes', 'codon'):
        (root / directory).mkdir(parents=True, exist_ok=True)
    archives = {'uv': 'uv.tar.gz', 'pypy': 'pypy.tar.bz2', 'codon': 'codon.tar.gz'}
    for name, filename in archives.items():
        download(manifest[name], root / 'downloads' / filename)
    run('tar', '-xzf', root / 'downloads/uv.tar.gz', '--strip-components=1', '-C', root / 'tools',
        'uv-x86_64-unknown-linux-gnu/uv')
    uv = root / 'tools/uv'
    env = os.environ.copy()
    env['UV_PYTHON_INSTALL_DIR'] = str(root / 'runtimes')
    version = manifest['cpython']['version']
    run(uv, 'python', 'install', version, '--no-bin', env=env)
    cpython = subprocess.check_output([str(uv), 'python', 'find', '--managed-python', version], env=env, text=True).strip()
    run(uv, 'venv', '--allow-existing', '--python', cpython, root / 'cpython', env=env)
    run('tar', '-xjf', root / 'downloads/pypy.tar.bz2', '-C', root / 'runtimes')
    pypy = root / 'runtimes' / manifest['pypy']['directory'] / 'bin/pypy3'
    run(uv, 'venv', '--allow-existing', '--python', pypy, root / 'pypy', env=env)
    run('tar', '-xzf', root / 'downloads/codon.tar.gz', '--strip-components=1', '-C', root / 'codon')
    for runtime in ('cpython', 'pypy'):
        run(uv, 'pip', 'install', '--python', root / runtime / 'bin/python', *manifest['packages'], env=env)
    # Ask the installed CPython for its own locations; never assume a username.
    probe = """import json, sysconfig
from pathlib import Path
print(json.dumps({
 'python_home': sysconfig.get_config_var('prefix'),
 'python_library': str(Path(sysconfig.get_config_var('LIBDIR')) / sysconfig.get_config_var('LDLIBRARY')),
 'site_packages': sysconfig.get_paths()['purelib'],
}))"""
    config = json.loads(subprocess.check_output([str(root / 'cpython/bin/python'), '-c', probe], text=True))
    if not Path(config['python_library']).is_file():
        raise SystemExit('CPython shared library was not found.')
    (root / 'python-config.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    shutil.copy2(SOURCE / 'run.py', root / 'run.py')
    shutil.copy2(MANIFEST, root / 'environment.json')
    for runtime in ('cpython', 'pypy'):
        run(root / runtime / 'bin/python', '--version')
    run(root / 'codon/bin/codon', '--version')
    print(f'Installed: {root}')


if __name__ == '__main__':
    main()
