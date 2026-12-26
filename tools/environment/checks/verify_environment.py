"""Check pinned versions and ACL execution on Linux/WSL."""
import argparse
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.home() / '.local/share/atcoder-python')
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    manifest = json.loads((root / 'environment.json').read_text())
    checks = Path(__file__).resolve().parent
    probe = '''import json, sys, importlib.metadata as m
print(json.dumps({"python": ".".join(map(str, sys.version_info[:3])),
 "pypy": ".".join(map(str, sys.pypy_version_info[:3])) if hasattr(sys, "pypy_version_info") else None,
 "acl": m.version("acl-cpp-python"), "sortedcontainers": m.version("sortedcontainers"),
 "ac_library_source": json.loads(m.distribution("ac-library-python").read_text("direct_url.json"))["vcs_info"]["commit_id"]}))'''
    for runtime in ('cpython', 'pypy'):
        info = json.loads(subprocess.check_output([str(root / runtime / 'bin/python'), '-c', probe], text=True))
        expected_python = manifest['cpython']['version'] if runtime == 'cpython' else manifest['pypy']['python_version']
        assert info['python'] == expected_python, info
        if runtime == 'pypy':
            assert info['pypy'] == manifest['pypy']['version'], info
        assert 'acl-cpp-python==' + info['acl'] in manifest['packages'], info
        assert 'sortedcontainers==' + info['sortedcontainers'] in manifest['packages'], info
        assert any(s.endswith('@' + info['ac_library_source']) for s in manifest['packages']), info
    codon_version = subprocess.check_output([str(root / 'codon/bin/codon'), '--version'], text=True).strip()
    assert codon_version == manifest['codon']['version'], codon_version
    for runtime in ('cpython', 'pypy', 'codon'):
        source = checks / ('check_codon.py' if runtime == 'codon' else 'check_acl.py')
        result = subprocess.run([str(root / 'cpython/bin/python'), str(root / 'run.py'), runtime, str(source)],
                                input='4\n1 2 3 4\n', text=True, capture_output=True, timeout=60)
        assert result.returncode == 0, (runtime, result.stderr)
        assert result.stdout.strip() == f'{runtime} ACL OK 10', result.stdout
        print(result.stdout.strip())
    print('PASS: pinned runtimes, package versions, ACL commit, stdin, DSU, convolution')


if __name__ == '__main__':
    main()
