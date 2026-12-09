# Py-tato Survivor

Pygame製のウェーブ制サバイバルゲームです。敵を避けながら自動攻撃し、ウェーブ間のショップで装備を強化します。

## 遊び方

Python 3.12 と pygame が必要です。リポジトリをダウンロードして展開し、ターミナルでフォルダを開いてください。

macOS / Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

開始画面で初期武器とマウスまたはキーボード操作を選びます。キーボードでは WASD / 矢印キーで移動できます。攻撃は自動です。Esc で一時停止します。

ブラウザ上では動作しません。実行には各自のPCへの Python と pygame の導入が必要です。
