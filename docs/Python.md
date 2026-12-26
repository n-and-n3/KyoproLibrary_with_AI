# Python / PyPy / Codon チートシート

今後、既存リポジトリのメモを確認して移す。以下は最小限の共通メモ。

## 入力

```python
n = int(input())
a = list(map(int, input().split()))
```

CPython / PyPyで`sys.stdin.readline`を使う際は、文字列末尾の改行に注意する。
Codonでは標準ライブラリの対応状況も含めて対象バージョンで確認する。

## 互換性

- 対象のPyPyはPython 3.11。`class Queue[T]`などの新しい型パラメーター構文は使えない。
- 通常の型注釈と、Codon専用の型・構文は区別する。
- `u64`・`u128`・`@inline`などを使う専用実装は`Python/Codon/`で管理する。
- 共用とするライブラリは、PyPyとCodonの両方で確認する。

実行環境・ACLの使用例は[環境構築手順](environment.md)を参照。
