# 実行環境の構築と復元

## 対象と前提

確認対象はWindows 11、WSL2 Ubuntu 24.04のx86_64、Windows版VS Code。
Windows側にcloneしたリポジトリから実行する構成。Python処理系本体はWSL側へ置く。
WindowsのPythonは構築補助としてのみ使い、競プロコードは選択したWSL内の処理系で実行する。

必要なもの:

- Windows版Git、Python 3.9以上、VS Code。PowerShellで`git --version`、`python --version`、`code --version`が実行できること。
- WSL2 Ubuntu。`wsl --list --verbose`で確認する。初回導入は[Microsoft公式手順](https://learn.microsoft.com/windows/wsl/install)を参照。
- Code Runnerの統合ターミナルとしてWindows PowerShellまたはPowerShellを使うこと。
- 配布物をダウンロードできるインターネット接続と、処理系・ビルド用の空き容量。

Ubuntuに入った状態で、初回だけ依存ツールを準備する。

```bash
sudo apt update
sudo apt install -y python3 curl ca-certificates git build-essential libffi-dev libssl-dev libbz2-1.0 libreadline8t64 libsqlite3-0 libncursesw6 liblzma5
```

構築スクリプト自体はsudoを使わず、ユーザー専用のディレクトリへインストールする。
システムのPythonやWindowsのPythonを置き換えない。

## cloneして構築する

Windows PowerShellで実行する。

```powershell
git clone https://github.com/n-and-n3/KyoproLibrary_with_AI.git
cd KyoproLibrary_with_AI
wsl -d Ubuntu -- bash tools/environment/setup.sh
python tools/environment/install_windows.py --distro Ubuntu
```

SSHでcloneする場合の認証設定は各PCで用意する。個人の秘密鍵をリポジトリへコピーしない。
このPCではGitのリポジトリローカル設定でWSLのSSHを使用しているが、その設定はclone先へ配布されない。

構築内容:

1. `environment.json`を読み、指定したuv・PyPy・Codonの配布物を取得してSHA256を検証する。
2. uv経由でCPythonの指定バージョンを導入し、CPythonとPyPyそれぞれに専用環境を作る。
3. ACLを指定したコミット・バージョンで導入する。
4. CodonのPython連携に使う共有ライブラリとパッケージのパスを実環境から取得する。
5. Windows側のランチャーとVS Codeローカル拡張を配置する。
6. Code Runner、Python、Pylance拡張を導入する。これらのMarketplace配布バージョンは固定していない。
7. VS Codeのユーザー設定をバックアップし、Code RunnerのPython実行とPylanceの探索先を更新する。

既存のJavaなど他言語のexecutor設定は維持する。JSONCのコメント・無関係な設定を保持し、変更対象の設定値だけを書き換える。
対象は通常版VS Codeの標準ユーザー設定 `%APPDATA%\Code\User\settings.json`。
VS Code Insiders・Portable版・名前付きプロファイルの設定先には未対応。
ワークスペース側でCode Runnerの設定を上書きしている場合は、その設定も確認する。

## 使い方

1. Windows版VS Codeで任意の問題フォルダーを開く。ライブラリのリポジトリ内にある必要はない。
2. `.py`を開く。
3. ステータスバーの **AC: CPython 3.13.7** をクリックする。
4. CPython / PyPy / Codonを選択し、Code Runnerの **Run Code (`Ctrl+Alt+N`)** で実行する。
5. 標準入力を統合ターミナルへ入力する。

表示されない場合は、VS Codeで **Developer: Reload Window / 開発者: ウィンドウの再読み込み** を実行する。
コマンドパレットの **AtCoder: Python実行環境を選択** からも変更できる。
選択は全ウィンドウで共通で、再起動しても保存される。

Python拡張の「Pythonファイルを実行」やデバッガーの処理系は、この切り替えとは別。
ファイル全体を実行する際は、Code Runnerが選択範囲を実行しないよう文字の選択を解除する。

CPython・PyPyには`-X int_max_str_digits=0`を指定する。
Codonは一時ディレクトリに`build --release`して成功時だけ実行する。古い実行ファイルは再利用しない。
作業ディレクトリはソースファイルのあるフォルダー。

## 配置と変更可能な項目

| 対象 | 既定の配置 |
| --- | --- |
| WSL内の処理系・ランチャー・配布物 | `$HOME/.local/share/atcoder-python/` |
| Windowsのランチャー・接続設定・選択状態・型情報・VSIX・バックアップ | `%LOCALAPPDATA%\AtCoderPython\` |
| ローカル拡張ID | `local-atcoder.atcoder-python-switcher` |
| バージョン等の正本 | リポジトリ直下の`environment.json` |

WSLのユーザー名・ホームディレクトリは自動取得する。
ディストリビューション名が`Ubuntu`でない場合は、両コマンドの対象を合わせる。

```powershell
wsl -d Ubuntu-24.04 -- bash tools/environment/setup.sh
python tools/environment/install_windows.py --distro Ubuntu-24.04
```

既定以外のインストール先を使う場合:

```powershell
wsl -d Ubuntu -- bash tools/environment/setup.sh --root /tmp/atcoder-sandbox
python tools/environment/install_windows.py --distro Ubuntu --linux-root /tmp/atcoder-sandbox
```

`/tmp`は確認用の例。日常利用では、再起動等で削除されない永続ディレクトリを指定する。
複数環境を作っても、Windowsランチャーが参照するのは最後に登録した1環境。

## 動作確認

リポジトリのルートで実行する。

```powershell
python -m unittest discover -s tests -v
wsl -d Ubuntu -- python3 tools/environment/checks/verify_environment.py
python tools/environment/checks/verify_windows.py
```

Linux側の確認は、処理系・ライブラリのバージョンとACLのコミット、3処理系での標準入力・DSU・畳み込みを調べる。
Windows側の確認は、日本語・空白入りパス、標準入力、Unicode出力、相対パス、終了コード、Codonのコンパイル失敗を調べる。
GUIは`.py`を開いて選択メニューを確認する。自動確認はデスクトップのクリックを行わない。
別のインストール先を検証する場合は、Linux側の確認にも`--root /path/to/installation`を渡す。

## ACLと補完

CPython / PyPy:

```python
from atcoder.dsu import DSU
from acl_cpp.convolution import convolution998244353

d = DSU(3)
d.merge(0, 2)
print(d.same(0, 2))
print(convolution998244353([1, 2], [3, 4]))
```

Codonから外部Pythonパッケージを呼ぶ場合:

```python
from python import atcoder.dsu as dsu_module
from python import acl_cpp.convolution as convolution_module

d = dsu_module.DSU(3)
d.merge(0, 2)
print(bool(d.same(0, 2)))
result = convolution_module.convolution998244353([1, 2], [3, 4])
print(int(result[1]))
```

このACL呼び出しはCPythonとの連携を使う。Codonネイティブの自作ライブラリとは別。
ランチャーが`CODON_PYTHON`・`PYTHONHOME`・`PYTHONPATH`を設定する。

WindowsのPylance用にはパッケージのソース・`.pyi`・対応する`.so`をコピーする。
型定義だけでは「ソースから解決できません (`reportMissingModuleSource`)」になるため、実装ファイルも保持する。
この解析用コピーをWindowsで実行する設定にはしていない。実行にはWSL内の本体を使う。
Pylanceは通常のPythonを解析する拡張であり、Codon独自構文まで解釈するものではない。
Codon専用のimport・型構文に対するエディター上の構文診断は、Codonのコンパイル結果と区別する。

## 更新・解除

更新は`environment.json`を編集し、配布URLとSHA256も更新してから、構築・導入・確認をやり直す。
パッケージを環境から取り除く場合は、既存環境に残るものにも注意する。現在の処理は指定パッケージの導入であり、未知の追加パッケージを削除する同期処理ではない。
JSONのバージョン変更だけでは、別ABIの環境への移行や依存ツールの変更に対応できる保証はない。

解除する場合はVS Code設定から次を取り除き、ローカル拡張をアンインストールする。

- `code-runner.executorMap`内の、AtCoderPythonランチャーを指す`python`項目
- `python.analysis.extraPaths`内の、AtCoderPythonの`typings`へのパス

他言語のexecutorや既存の探索パスは残す。
変更前の設定は`%LOCALAPPDATA%\AtCoderPython\settings.before-*.json`に保存する。
その後に変更した設定もある場合は、バックアップ全体を上書き復元せず差分を確認する。
実行環境本体の削除は、必要なファイルを確認したうえで上記の専用ディレクトリだけを対象にする。

## 再現性の範囲

固定対象はCPython / PyPy / Codonのバージョン、明記したPythonパッケージ、ACLのコミット、uvとPyPyとCodonの主要配布物。
CPythonは固定したuvが選ぶpython-build-standalone配布物を使用し、AtCoderと同じビルドフラグまで再現するものではない。
OSのaptパッケージ、VS Code本体、Marketplace拡張の版は固定していない。
構築完了後に確認コードが通ることを基準にする。完全なジャッジサーバーの再現は対象外。

Dockerは現状では任意。Linuxユーザーランドの固定やCIが必要になった段階で検討する。
WindowsのVS Code設定・ローカルGUI拡張の導入は、コンテナを採用しても別途必要になる。

## 参照

- [AtCoder言語・ライブラリ一覧](https://img.atcoder.jp/file/language-update/2025-10/language-list.html)
- [CPython導入スクリプト](https://img.atcoder.jp/file/language-update/2025-10/082-3-13_cpython.toml)
- [PyPy導入スクリプト](https://img.atcoder.jp/file/language-update/2025-10/083-3-10_pypy-7-3-17.toml)
- [Codon導入スクリプト](https://img.atcoder.jp/file/language-update/2025-10/115-0-17_codon.toml)
- [uvでのPython管理](https://docs.astral.sh/uv/guides/install-python/)
- [Code Runner](https://github.com/formulahendry/vscode-code-runner)
