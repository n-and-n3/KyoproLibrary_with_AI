"""Install the Windows VS Code launcher and local runtime-switching extension."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile
from xml.sax.saxutils import escape

from settings_jsonc import merge, scan

SOURCE = Path(__file__).resolve().parent
MANIFEST = SOURCE.parents[1] / 'environment.json'


def wsl(distro, *args):
    return subprocess.check_output(['wsl.exe', '-d', distro, '--exec', *args], text=True, encoding='utf-8').strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--distro', default='Ubuntu', help='WSL distribution name')
    parser.add_argument('--linux-root', help='Absolute installation directory from setup.py --root')
    args = parser.parse_args()
    if sys.platform != 'win32':
        parser.error('Run this script with Windows Python, not WSL Python.')
    code = shutil.which('code.cmd')
    if not code:
        parser.error('The Windows VS Code command code.cmd must be on PATH.')
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    root = args.linux_root or wsl(args.distro, 'printenv', 'HOME') + '/.local/share/atcoder-python'
    if not root.startswith('/'):
        parser.error('--linux-root must be an absolute Linux path.')
    installed_manifest = json.loads(wsl(args.distro, 'cat', root + '/environment.json'))
    if installed_manifest != manifest:
        parser.error('Installed environment differs from environment.json. Run setup.sh first.')
    python_config = json.loads(wsl(args.distro, 'cat', root + '/python-config.json'))
    linux_packages = Path('//wsl.localhost/' + args.distro + python_config['site_packages'])
    for module in ('atcoder', 'acl_cpp', 'sortedcontainers'):
        if not (linux_packages / module).is_dir():
            parser.error(f'WSL package not found: {module}')
    destination = Path(os.environ['LOCALAPPDATA']) / 'AtCoderPython'
    settings = Path(os.environ['APPDATA']) / 'Code/User/settings.json'
    original = settings.read_text(encoding='utf-8-sig') if settings.exists() else '{}\n'
    config, _, _ = scan(original)  # Validate before changing the installation.
    executors = dict(config.get('code-runner.executorMap', {}))
    if not isinstance(config.get('python.analysis.extraPaths', []), list):
        parser.error('python.analysis.extraPaths must be an array.')
    extra_paths = list(config.get('python.analysis.extraPaths', []))
    typings = destination / 'typings'
    if str(typings) not in extra_paths:
        extra_paths.append(str(typings))
    executors['python'] = "& '" + str(destination / 'run.ps1').replace('\\', '/').replace("'", "''") + "' -SourceFile $fullFileName"
    updated = merge(original, {
        'code-runner.executorMap': executors,
        'code-runner.runInTerminal': True,
        'code-runner.saveFileBeforeRun': True,
        'python.analysis.extraPaths': extra_paths,
    })
    destination.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup = destination / f'settings.before-{stamp}.json'
    backup.write_text(original, encoding='utf-8')
    if (destination / 'installation.json').exists():
        shutil.copy2(destination / 'installation.json', destination / f'installation.before-{stamp}.json')
    (destination / 'installation.json').write_text(json.dumps({'distro': args.distro, 'linuxRoot': root}, indent=2), encoding='utf-8')
    shutil.copy2(SOURCE / 'run.ps1', destination / 'run.ps1')
    if not (destination / 'runtime.txt').exists():
        (destination / 'runtime.txt').write_text('cpython\n', encoding='utf-8')
    for module in ('atcoder', 'acl_cpp', 'sortedcontainers'):
        # Native .so files tell Pylance the .pyi definitions have implementations.
        # These files are for analysis; actual execution stays inside WSL.
        shutil.copytree(linux_packages / module, typings / module, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__'))
    package = json.loads((SOURCE / 'extension/package.json').read_text(encoding='utf-8'))
    vsix_manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata><Identity Language="en-US" Id="{package['name']}" Version="{package['version']}" Publisher="{package['publisher']}"/>
<DisplayName>{escape(package['displayName'])}</DisplayName><Description xml:space="preserve">{escape(package['description'])}</Description>
<Categories>Other</Categories><Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.85.0"/>
<Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="ui"/></Properties></Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/>
<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets>
</PackageManifest>'''
    vsix = destination / f"atcoder-python-switcher-{package['version']}.vsix"
    with zipfile.ZipFile(vsix, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('extension.vsixmanifest', vsix_manifest)
        archive.writestr('[Content_Types].xml', '''<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/>
<Default Extension="js" ContentType="application/javascript"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>''')
        for file in (SOURCE / 'extension').iterdir():
            if file.is_file():
                archive.write(file, 'extension/' + file.name)
        archive.writestr('extension/environment.json', json.dumps(manifest))
    for extension in manifest['vscode_extensions']:
        subprocess.run([code, '--install-extension', extension], check=True)
    subprocess.run([code, '--install-extension', str(vsix), '--force'], check=True)
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(updated, encoding='utf-8')
    print('Settings backup:', backup)
    print('Launcher:', destination / 'run.ps1')
    print('If the switcher is absent, run Developer: Reload Window in VS Code.')


if __name__ == '__main__':
    main()
