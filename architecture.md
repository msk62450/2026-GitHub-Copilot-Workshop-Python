# ポモドーロタイマー Webアプリケーション アーキテクチャ設計

## 1. プロジェクト概要

ユーザーが集中力を高めるためのポモドーロタイマーWebアプリケーション。Flask + HTML/CSS/JavaScriptベースで、シンプルでありながら拡張性があり、テスト容易な設計を目指す。

### 主な機能
- タイマー機能（25分作業 + 5分休憩のサイクル）
- 本日の進捗表示（完了したセッション数）
- セッション履歴の保存
- 累積作業時間の統計

---

## 2. プロジェクト構造

```
1.pomodoro/
├── app.py                 # Flask アプリケーションエントリーポイント
├── config.py              # 設定ファイル
├── requirements.txt       # Python 依存パッケージ
├── architecture.md        # このファイル
├── core/                  # ビジネスロジック層（純粋なPython）
│   ├── __init__.py
│   ├── timer.py           # タイマー計算ロジック
│   └── statistics.py      # 統計計算ロジック
├── models/                # データモデル
│   ├── __init__.py
│   └── session.py         # SQLAlchemy ORM モデル
├── services/              # サービス層
│   ├── __init__.py
│   ├── pomodoro_service.py # ビジネスロジックのオーケストレーション
│   └── storage_service.py  # DB操作の抽象化
├── static/                # フロントエンド静的ファイル
│   ├── css/
│   │   └── style.css      # スタイルシート
│   └── js/
│       └── timer.js       # クライアント側タイマー・UI制御
├── templates/             # Jinja2 テンプレート
│   └── index.html         # メインHTMLテンプレート
├── tests/                 # 自動テストコード
│   ├── __init__.py
│   ├── test_timer.py      # タイマーロジックのユニットテスト
│   ├── test_statistics.py # 統計計算のユニットテスト
│   ├── test_services.py   # サービス層のユニットテスト
│   ├── test_api.py        # API統合テスト
│   └── conftest.py        # pytest フィクスチャ・設定
└── data/
    └── sessions.db        # SQLite データベース
```

---

## 3. アーキテクチャ層設計

### 3.1 レイヤー概観

```
┌─────────────────────────────────────────┐
│         フレームワーク層 (app.py)       │ ← Flask ルートハンドラー
├─────────────────────────────────────────┤
│          サービス層 (services/)          │ ← ビジネスロジック
├─────────────────────────────────────────┤
│            コア層 (core/)               │ ← 純粋な計算ロジック
├─────────────────────────────────────────┤
│      ストレージ層 (models/)             │ ← DB/永続化管理
├─────────────────────────────────────────┤
│    フロントエンド層 (static/, js/)      │ ← クライアント側制御
└─────────────────────────────────────────┘
```

### 3.2 各層の責務

#### **コア層 (`core/`)**
- **責務**: 外部依存のないビジネスロジックを提供
- **特徴**: 
  - 純粋なPython関数・クラス
  - テストが最も簡単
  - Flask や DB に依存しない
- **例**:
  - `timer.py`: タイマーのカウントダウン計算
  - `statistics.py`: 作業時間の集計計算

#### **サービス層 (`services/`)**
- **責務**: コア層と永続化層を連携させ、ビジネスロジックをオーケストレーション
- **特徴**:
  - 依存性注入（DI）によってテスト可能
  - 複数のコア機能を組み合わせ
  - トランザクション管理
- **クラス**:
  - `PomodoroService`: タイマー開始/停止/リセット等の主要操作
  - `StorageService`: DB操作の抽象化

#### **フレームワーク層 (`app.py`)**
- **責務**: HTTP リクエスト/レスポンスハンドリング
- **特徴**:
  - Flask ルートの定義
  - JSON シリアライゼーション
  - HTTP ステータスコード管理
- **依存性**: サービス層に依存

#### **永続化層 (`models/`)**
- **責務**: データモデル定義と DB スキーマ
- **特徴**:
  - SQLAlchemy ORM モデル
  - DB操作は `StorageService` を通じて行う

#### **フロントエンド層 (`static/`, `templates/`)**
- **責務**: UI描画とユーザー操作の処理
- **特徴**:
  - Vanilla JavaScriptベース（軽量）
  - サーバーとの定期同期
  - ローカルタイマー計算でUI応答性を確保

---

## 4. API 設計

### REST エンドポイント

| メソッド | エンドポイント | 説明 | リクエスト | レスポンス |
|---------|---|---|---|---|
| GET | `/` | メインページ | - | HTML |
| POST | `/api/timer/start` | タイマー開始 | - | `{"status": "started", "session_id": int}` |
| POST | `/api/timer/pause` | タイマー一時停止 | - | `{"status": "paused", "elapsed": int}` |
| POST | `/api/timer/reset` | タイマーリセット | - | `{"status": "reset"}` |
| GET | `/api/timer/status` | 現在のタイマー状態 | - | `{"status": str, "remaining": int, "session_id": int}` |
| GET | `/api/statistics` | 本日の進捗 | - | `{"completed": int, "total_minutes": int}` |

### レスポンス例

```json
// GET /api/stats
{
  "completed": 4,
  "total_minutes": 100,
  "date": "2026-04-17"
}
```

---

## 5. データモデル

### PomodoroSession

```python
class PomodoroSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, default=datetime.date.today)
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime, nullable=True)
    duration_minutes = db.Column(db.Integer)
    status = db.Column(db.String(20))  # 'completed', 'interrupted'
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
```

---

## 6. テスト容易性の実装

### 6.1 ビジネスロジックの分離

**タイマーロジック** (`core/timer.py`)
```python
class PomodoroTimer:
    def __init__(self, work_minutes: int = 25):
        self.work_minutes = work_minutes
        self.total_seconds = work_minutes * 60
        self.elapsed = 0
    
    def tick(self) -> int:
        """1秒進める。残り秒数を返す"""
        self.elapsed += 1
        return max(0, self.total_seconds - self.elapsed)
    
    def reset(self):
        self.elapsed = 0
```

### 6.2 依存性注入パターン

```python
# services/pomodoro_service.py
class PomodoroService:
    def __init__(self, storage_service):
        self.timer = PomodoroTimer()
        self.storage = storage_service  # 注入
    
    def start_session(self) -> dict:
        session = PomodoroSession(...)
        self.storage.save_session(session)
        return {"status": "started"}
```

### 6.3 テストコード例

```python
# tests/test_timer.py
import pytest
from core.timer import PomodoroTimer

class TestPomodoroTimer:
    def test_initial_state(self):
        timer = PomodoroTimer(work_minutes=25)
        assert timer.elapsed == 0
        assert timer.total_seconds == 1500
    
    def test_tick(self):
        timer = PomodoroTimer(work_minutes=1)
        remaining = timer.tick()
        assert remaining == 59
    
    def test_reset(self):
        timer = PomodoroTimer()
        timer.tick()
        timer.reset()
        assert timer.elapsed == 0
```

### 6.4 Mock を使用したサービステスト

```python
# tests/test_services.py
from unittest.mock import Mock
from services.pomodoro_service import PomodoroService

def test_start_session():
    mock_storage = Mock()
    service = PomodoroService(mock_storage)
    
    result = service.start_session()
    
    assert result["status"] == "started"
    mock_storage.save_session.assert_called_once()
```

---

## 7. 実装優先度

### フェーズ1: 基本機能
- [ ] プロジェクト構造の構築
- [ ] Flask アプリケーションの初期化
- [ ] タイマーロジック実装（`core/timer.py`）
- [ ] 基本的な HTML/CSS UI
- [ ] JavaScript クライアント実装

### フェーズ2: DB連携
- [ ] SQLAlchemy モデル定義（`models/session.py`）
- [ ] `StorageService` 実装
- [ ] REST API 実装
- [ ] DB永続化テスト

### フェーズ3: 履歴・統計
- [ ] 統計計算ロジック（`core/statistics.py`）
- [ ] 本日の進捗表示API
- [ ] 履歴表示機能

### フェーズ4: UI/UX改善
- [ ] 通知機能（音/ポップアップ）
- [ ] ダークモード対応
- [ ] レスポンシブデザイン

---

## 8. テスト戦略

| テスト種別 | 対象 | ツール |
|---|---|---|
| **ユニットテスト** | `core/`, `services/` | pytest |
| **統合テスト** | API エンドポイント | pytest + Flask test_client |
| **カバレッジ** | 全体コード | pytest-cov |

### テスト実行コマンド
```bash
# 全テスト実行
pytest tests/

# カバレッジ報告付き
pytest --cov=. --cov-report=html tests/

# 特定テストファイルのみ
pytest tests/test_timer.py -v
```

---

## 9. 設定管理

### `config.py`

```python
class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///data/sessions.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False

class TestConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    TESTING = True
```

---

## 10. 外部依存パッケージ

```
Flask==2.3.0
Flask-SQLAlchemy==3.0.0
pytest==7.3.0
pytest-cov==4.1.0
pytest-mock==3.11.1
```

---

## 11. 開発フロー

1. **ローカル環境セットアップ**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **アプリケーション実行**
   ```bash
   python app.py
   ```

3. **テスト実行**
   ```bash
   pytest tests/ -v --cov
   ```

4. **ブラウザアクセス**
   ```
   http://localhost:5000
   ```

---

## 12. デプロイ考慮事項

- SQLite は開発向き。本番では PostgreSQL 推奨
- 環境変数で設定を管理（`.env` ファイル）
- CORS ポリシーの設定
- HTTPS対応（Flask-Talisman使用）

---

## 参考文献

- Flask 公式ドキュメント: https://flask.palletsprojects.com/
- SQLAlchemy 最適プラクティス
- Pytest 公式ドキュメント: https://docs.pytest.org/
