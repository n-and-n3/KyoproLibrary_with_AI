const vscode = require('vscode');
const fs = require('fs');
const path = require('path');
const environment = require('./environment.json');

const runtimes = [
  { id: 'cpython', label: `CPython ${environment.cpython.version}`, description: 'AtCoder / Python標準・ACL対応' },
  { id: 'pypy', label: `PyPy ${environment.pypy.python_version.split('.').slice(0, 2).join('.')}-v${environment.pypy.version}`, description: 'AtCoder / JIT・ACL対応' },
  { id: 'codon', label: `Codon ${environment.codon.version}`, description: 'AtCoder / --releaseでコンパイル' }
];

function activate(context) {
  const root = path.join(process.env.LOCALAPPDATA, 'AtCoderPython');
  const selection = path.join(root, 'runtime.txt');
  fs.mkdirSync(root, { recursive: true });
  const current = () => {
    try { return runtimes.find(r => r.id === fs.readFileSync(selection, 'utf8').trim()) || runtimes[0]; }
    catch { return runtimes[0]; }
  };
  const item = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 110);
  item.command = 'atcoderPython.selectRuntime';
  const refresh = () => {
    const runtime = current();
    item.text = `$(terminal) AC: ${runtime.label}`;
    item.tooltip = 'クリックでCode RunnerのPython実行環境を切り替え（全ウィンドウ共通）';
    if (vscode.window.activeTextEditor?.document.languageId === 'python') item.show();
    else item.hide();
  };
  context.subscriptions.push(item, vscode.window.onDidChangeActiveTextEditor(refresh));
  context.subscriptions.push(vscode.commands.registerCommand('atcoderPython.selectRuntime', async () => {
    const selected = await vscode.window.showQuickPick(runtimes.map(r => ({ ...r, picked: r.id === current().id })), {
      title: 'AtCoder Python — Code Runnerの実行環境',
      placeHolder: '実行環境を選択（全ウィンドウ共通）'
    });
    if (!selected) return;
    const temporary = selection + `.${process.pid}.tmp`;
    fs.writeFileSync(temporary, selected.id + '\n');
    fs.renameSync(temporary, selection);
    refresh();
    vscode.window.setStatusBarMessage(`Code Runner: ${selected.label}`, 4000);
  }));
  const watcher = fs.watch(root, refresh);
  context.subscriptions.push({ dispose: () => watcher.close() });
  refresh();
}

module.exports = { activate };
