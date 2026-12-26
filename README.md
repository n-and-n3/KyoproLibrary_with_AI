# KyoproLibrary_with_AI

競技プログラミング用の自作ライブラリ、使い方のメモ、提出用バンドラー、ローカル実行環境をまとめて管理するリポジトリ。
生成AIも整備に利用する。採用するコードは、仕様・制約を確認し、対象の処理系で検証してから通常のライブラリへ入れる。

## 現在の状態

- **利用可能**: CPython / PyPy / CodonとACLの構築スクリプト、Windows版VS CodeのCode Runner用切り替え拡張、動作確認コード。
- **方針を定義済み**: ライブラリの分類、バンドル時の実装選択・出典URL付与。[バンドラー設計](docs/bundler.md)を参照。
- **今後の作業**: 既存ライブラリの移行、モノイド集・チートシートの充実、バンドラー本体の実装。既存リポジトリからの自動コピーはまだ行っていない。

## ディレクトリ

```text
Python/
  PyPy/                 # Python 3.11 / PyPy向け
  Codon/                # Codon向け。専用の型・構文・高速化もここへ
cpp/                    # C++のライブラリ
WIP/                    # 作成中・未検証
  Python/{PyPy,Codon}/
  cpp/
trash/                  # 廃案・古い実装など。通常の検索・バンドル対象外
docs/                   # 使用例、チートシート、モノイドのメモ、環境構築手順
tools/
  environment/          # 環境構築、ランチャー、VS Code拡張、動作確認
  bundler/              # バンドラーを管理する場所（本体は未実装）
tests/                  # 検証コード
environment.json        # 処理系・ライブラリ・配布物の固定情報
```

通常のライブラリは言語・処理系ごとに平置きする。分類を増やしたい場合も、まずREADMEの索引で整理する。
PyPy版とCodon版は、可能な限り公開する関数名・引数・返り値・副作用をそろえる。
両方で使えるコードは複製を必須にせず、将来のバンドラーで同じ実装への対応付けを指定できる設計にする。
共用可能かどうかは、両処理系で確認して判断する。CPythonでの動作確認はPyPyでの確認の代用にしない。

## ライブラリの方針

- 各ファイルの先頭に、公開API、計算量、前提条件、使用例、検証先を書く。
- importしただけで標準入力を読んだり、テストやベンチマークを実行したりしない。
- テストは`tests/`へ置くか、対応処理系で有効な`if __name__ == "__main__":`の中へ置く。
- Codon専用の型、ジェネリクス、デコレーターをPyPy版へ混ぜない。整数の範囲など、実装間で異なる制約は明記する。
- `WIP/`は未検証であることが分かる場所。`trash/`は自由に使い、通常のバンドルには含めない。
- コピー・移植したコードでは元の出典とライセンス条件を保持する。リポジトリ全体のライセンスは移行元を確認してから決める。

## ローカル環境を再現する

対象は **Windows + WSL2 Ubuntu 24.04 x86_64 + Windows版VS Code**。
Linux側の処理系だけを使う場合は、Linuxから構築できる。
別のユーザー名やclone先でも動くよう、個人のホームディレクトリをコードに固定しない。

詳しい前提条件・初回準備・確認・解除方法は **[環境構築手順](docs/environment.md)** に記載。
準備済みのWindows PowerShellでは、cloneしたリポジトリ内で次を実行する。

```powershell
wsl -d Ubuntu -- bash tools/environment/setup.sh
python tools/environment/install_windows.py --distro Ubuntu
python tools/environment/checks/verify_windows.py
```

`.py`を開き、ステータスバーの **AC: CPython 3.13.7** をクリックして処理系を選ぶ。
**Code RunnerのRun Code (`Ctrl+Alt+N`)** で実行し、標準入力は統合ターミナルへ渡す。
Python拡張の「Pythonファイルを実行」とは別の設定。選択はVS Codeの全ウィンドウで共通。

| 対象 | 固定バージョン |
| --- | --- |
| CPython | 3.13.7 |
| PyPy | Python 3.11.13 / PyPy 7.3.20 |
| Codon | 0.19.3 |
| ac-library-python | `27fdbb71cd0d566bdeb12746db59c9d908c6b5d5` |
| acl-cpp-python | 0.6.2 |
| sortedcontainers | 2.4.0 |

AtCoder公式の[2025年10月版言語一覧](https://img.atcoder.jp/file/language-update/2025-10/language-list.html)・インストールスクリプトに基づく。
バージョン更新時は`environment.json`を変更し、再構築と検証を行う。実行環境のラベルもそのJSONから生成する。
AtCoderの全追加ライブラリ、CPU、メモリ制限、実行時間まで再現するものではない。C++のコンパイラ・ACL環境構築は現時点では対象外。

### Dockerについて

当面はDockerを必須にしない。日常のWindows版VS Codeと既存WSLで使いやすい構成を優先する。
再現性は、バージョン・主要配布物のSHA256を記録したJSON、構築コード、確認コード、手順書で担保する。
OSパッケージ・Pythonのビルドフラグ・VS Code拡張の配布バージョンまで固定した、完全同一の環境ではない。
将来CIやLinuxユーザーランド全体の固定が必要になった場合に、この構築処理をDockerから呼ぶ。

## 提出用バンドラー

バンドラーもこのリポジトリで管理する。ライブラリとバンドラーの対応を同じコミットで確認できるため。
本文の論理的なimport名を固定し、**実行対象 (`cpython` / `pypy` / `codon`)** と **実装プロファイル (`common` / `codon-fast`)** を別々に選ぶ。
バンドルされたソースをそのまま実行・提出できる形式を目指す。詳細は[設計メモ](docs/bundler.md)を参照。

出力には次を自動記載する設計とする。

```python
# Library: https://github.com/n-and-n3/KyoproLibrary_with_AI
# Revision: https://github.com/n-and-n3/KyoproLibrary_with_AI/tree/<commit-sha>
# Bundle profile: common
# BEGIN Python/PyPy/UnionFind.py
```

外部ライブラリ由来の出典・ライセンス表記は、このリポジトリのURLで置き換えず保持する。

## 公開とAtCoderのルール

2026年11月15日に確認した[AtCoder生成AI対策ルール（20261014版）](https://info.atcoder.jp/entry/llm-rules-ja)では、
開催中のABC・ARC・AGCで生成AIにより事前作成したコードを利用するには、**コンテスト開始前のWeb公開と参照URLの添付**が必要。
事前公開されたGitHubリポジトリのリンクでよく、コードごとの個別リンクは不要とされている。
このルールの適用範囲・改定は、利用するコンテストの公式案内で確認する。

URLをコメントに書くだけでは、未公開コードが公開済みになるわけではない。
採用する版はコンテスト前に公開し、第三者が内容と公開時期を確認できる状態にする。
公開先の可視性や公開時刻は、ローカルのGitコミット日時だけでは証明できない。

## メモ

- [Python / PyPy / Codonのチートシート](docs/Python.md)
- [C++のチートシート](docs/cpp.md)
- [セグ木・遅延セグ木のモノイドメモ](docs/monoids.md)
- [環境構築](docs/environment.md)
- [バンドラー設計](docs/bundler.md)

SSHキー、トークン、個人用Git設定、生成したVSIXや処理系本体は、このリポジトリには含めない。
