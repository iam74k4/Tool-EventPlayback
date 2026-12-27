<img src="docs/images/icon.png" width="96" alt="">

# EventPlayback

**マウスとキーボードの操作を記録して、再生するアプリ。**

![platform: Windows | macOS | Linux](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-222226?style=flat-square)
![language: Python](https://img.shields.io/badge/language-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![license: MIT](https://img.shields.io/badge/license-MIT-555555?style=flat-square)

![記録中・再生中・開始前のカウントダウン中の、3つの状態の画面](docs/images/screen.png)

## 機能

- **記録と再生**: マウスの移動・クリック・スクロールとキー入力を、元の間隔で再生する
- **くり返し**: 回数を決めるか、止めるまで。間の待ち時間も決められる
- **ホットキー**: 記録は F9、再生は F10、停止は Escape。ほかのアプリを使っている間も効き、キーは変えられる
- **進み具合**: 再生中のバーと回数、始まる前のカウントダウン
- **見た目**: ライトとダーク。システムに合わせるか、どちらかに固定する
- **マクロのファイル**: JSON で保存する

## 動作要件

- Windows、macOS、Linux（X11。Wayland は非対応）
- macOS では「アクセシビリティ」と「入力監視」の許可
- ソースから動かすときは Python 3.10 以降

## インストール

**Windows**: [Releases](https://github.com/iam74k4/Tool-EventPlayback/releases) の `EventPlayback.exe` を開く。

**macOS・Linux**: ソースから動かす。

```bash
git clone https://github.com/iam74k4/Tool-EventPlayback.git
cd Tool-EventPlayback
pip install -r requirements.txt
python main.py
```

## 使い方

1. **● Record** か F9 で記録を始め、もう一度 F9 で止める
2. **×** の欄に回数を入れる（0 は止めるまで）
3. **▶ Play** か F10 で再生する。Escape で止まる

設定、ホットキーの変更、うまく動かないときは [docs/guide.md](docs/guide.md)。

## プライバシー

キー入力をすべて記録する。パスワードやカード番号を打つ前に、記録を止める。保存したマクロのファイルにも、打った内容が残る。

## 既知の制約

- 記録と再生は、同じ表示倍率で行う
- ホットキーは、前面のアプリにも届く（Windows では、設定の `suppress_hotkeys` で止められる）

## 開発

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
```

構成とビルドは [docs/development.md](docs/development.md)。

## ドキュメント

| 文書 | 中身 |
|---|---|
| [docs/guide.md](docs/guide.md) | 操作、ホットキー、設定、ファイルの形式、困ったとき |
| [docs/development.md](docs/development.md) | 構成、テスト、ビルド、版の上げ方 |

## ライセンス

[MIT](LICENSE)
