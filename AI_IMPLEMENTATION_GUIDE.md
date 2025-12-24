# 就活面接ゲーム - AI実装ガイド

## プロジェクト概要

**ジャンル**: 面接シミュレーションゲーム（Pygameベース）  
**プレイヤーの役割**: 記憶喪失の面接官として就活生を採用する

### ゲームコンセプト
- プレイヤーは自社について何も知らない状態で面接官を務める
- 就活生4人を評価し、3ラウンドで1人ずつ脱落させる
- 最終的に残った就活生の「企業マッチ度」がスコアとなる

---

## 技術スタック

```
言語: Python 3.x
フレームワーク: Pygame
アーキテクチャ: シーンベース + レイヤー構造
デザインパターン: シングルトン（データベース）、コンポジション
```

---

## アーキテクチャ概要

```
┌─────────────────────────────────────────────────────────────────┐
│                          GameApp                                 │
│  - Pygameの初期化                                                │
│  - メインゲームループ (handle_events → update → render)          │
│  - 60FPS固定                                                     │
└─────────────────────────┬───────────────────────────────────────┘
                          │ owns
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                       SceneManager                               │
│  - シーン切り替えを管理                                          │
│  - 利用可能シーン: TITLE, INTERVIEW, RESULT                      │
│  - INTERVIEWとRESULTは遷移時に再初期化される                     │
└─────────────────────────┬───────────────────────────────────────┘
                          │ manages
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                   BaseScene (抽象クラス)                         │
│  必須メソッド:                                                   │
│  - update(): 更新処理                                           │
│  - render(screen): 描画処理                                     │
│  - handle_event(event): イベント処理                            │
├─────────────────────────────────────────────────────────────────┤
│  ├── TitleScene      → スペースキーでINTERVIEWへ遷移            │
│  ├── InterviewScene  → メインゲームプレイ（下記詳細）           │
│  └── ResultScene     → マッチ度スコア表示、スペースでTITLEへ    │
└─────────────────────────────────────────────────────────────────┘
```

---

## InterviewSceneの詳細構造

InterviewSceneは**ViewMode**によって内部状態が切り替わる複合シーンです。

### ViewMode（表示モード）

```
┌─────────────────────────────────────────────────────────────────┐
│                      InterviewScene                              │
│  current_mode: ViewMode                                         │
│  session: InterviewSession                                      │
│  ui_layers: Dict[ViewMode, UILayer]                            │
│  transition: ESTransition (アニメーション管理)                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ViewMode.OVERVIEW ─────────▶ 机の上に4人分のESが並ぶ俯瞰画面   │
│       │                       └ ESクリック: ES_CHECKへ遷移      │
│       │                       └ 質問ボタン: QUESTION_SELECTへ    │
│       │                                                         │
│       ├─ ViewMode.ES_CHECK ──▶ 1人の就活生のES詳細を表示        │
│       │                       └ 会話ログ表示                    │
│       │                       └ 前へ/次へで就活生切り替え       │
│       │                       └ ESCでOVERVIEWに戻る             │
│       │                                                         │
│       └─ ViewMode.QUESTION_SELECT ▶ 質問選択画面                │
│                               └ 全員への質問 or 個人への質問     │
│                               └ カスタム質問入力可能            │
│                               └ ESCでOVERVIEWに戻る             │
│                                                                 │
│  ViewMode.TRANSITIONING ────▶ ES_CHECK切替時のアニメーション中  │
│                               └ ESが机から手前に移動する演出    │
└─────────────────────────────────────────────────────────────────┘
```

### UIレイヤー構造

```python
# 各ViewModeに対応するUILayerが存在
ui_layers = {
    ViewMode.OVERVIEW: OverviewLayer,        # 俯瞰画面
    ViewMode.ES_CHECK: ESViewLayer,          # ES詳細画面
    ViewMode.QUESTION_SELECT: QuestionModeLayer  # 質問選択画面
}
```

**UILayer基底クラスのインターフェース:**
```python
class UILayer:
    def update(): pass           # 毎フレーム呼ばれる更新処理
    def render(screen): pass     # 描画処理
    def handle_click(pos): pass  # マウスクリック処理
```

---

## データモデル

### Student（就活生）

```python
class Student:
    id: int                      # 一意のID
    name: str                    # 名前（Alice, Bob, Charlie等）
    attributes: dict = {
        "desired_company": str,  # 希望業種（IT, Manufacturing等）
        "motivation": str,       # 志望動機
        "self_pr": str,          # 自己PR
        "strength": str,         # 強み
        "personality": str       # 性格
    }
    entry_sheet: EntrySheet      # ESオブジェクト
    appearance_image: Surface    # 見た目（ランダムカラーの矩形）
    match_score: int             # 企業マッチ度（0-100）
    is_eliminated: bool          # 脱落フラグ
```

### EntrySheet（履歴書）

```python
class EntrySheet:
    content_text: str    # ESの内容テキスト
    summary: str         # 要約
    student_name: str    # 学生名
    image: Surface       # 履歴書風に描画されたPygame Surface
```

履歴書画像は`_generate_image()`で動的に生成され、以下を含む：
- タイトル「履歴書」
- 氏名、生年月日、性別、住所、電話番号、E-mail
- 学歴・職歴（ランダム生成）

### InterviewSession（面接セッション状態）

```python
class InterviewSession:
    current_round: int           # 現在のラウンド（1-3）
    max_rounds: int = 3          # 最大ラウンド数
    action_points: int           # 行動ポイント（1ラウンド10AP）
    active_students: List[Student]  # 参加中の就活生
    logs: List[ConversationLog]  # 会話履歴
    company_logic: CompanyLogic  # 企業マッチ計算ロジック
    
    # コスト設定
    current_cost_params = {
        "question_all": 3,       # 全員への質問コスト
        "question_individual": 1  # 個人への質問コスト
    }
```

### Question（質問）

```python
class Question:
    text: str                    # 質問文（自然言語）
    cost_type: CostType.AP       # コストタイプ（現在APのみ）
    cost_value: int              # コスト値
    target_scope: Scope          # ALL（全員） or INDIVIDUAL（個人）
```

### ConversationLog（会話ログ）

```python
class ConversationLog:
    round_number: int            # ラウンド番号
    speaker_type: SpeakerType    # INTERVIEWER, STUDENT, SYSTEM
    speaker_name: str            # 発言者名
    target_student_id: int       # 対象学生ID（-1で全員）
    content_text: str            # 発言内容
    created_at: float            # タイムスタンプ
```

---

## ゲームフロー

```
                    ┌─────────────┐
                    │ TitleScene  │
                    │ SPACEで開始  │
                    └──────┬──────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                     InterviewScene                            │
│                                                              │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ ラウンド1～3 ループ                                      │ │
│  │                                                         │ │
│  │  1. OVERVIEW画面表示                                    │ │
│  │     - 机の上に4人分のESが透視投影で表示                  │ │
│  │     - 就活生のスプライトが上部に表示                     │ │
│  │     - APとラウンド数を左上に表示                         │ │
│  │                                                         │ │
│  │  2. プレイヤーの選択                                     │ │
│  │     a) ESクリック → ES_CHECK画面へ遷移                  │ │
│  │        - トランジションアニメーション付き               │ │
│  │        - ESが机から手前に拡大移動                       │ │
│  │        - 会話ログ確認可能                               │ │
│  │                                                         │ │
│  │     b) 質問モードボタン → QUESTION_SELECT画面へ          │ │
│  │        - プリセット質問から選択                         │ │
│  │        - カスタム質問を入力可能                         │ │
│  │        - 全員/個人を選択してAP消費                       │ │
│  │                                                         │ │
│  │  3. ESCキーでラウンド終了                                │ │
│  │     - ランダムで1人脱落（簡易実装）                      │ │
│  │     - APリセット、次ラウンドへ                          │ │
│  │                                                         │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                              │
│  最終ラウンド終了後 → ResultSceneへ遷移                       │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ ResultScene │
                    │ 結果表示     │
                    │ SPACEで戻る  │
                    └─────────────┘
```

---

## 重要な実装パターン

### 1. シングルトンパターン（StudentDatabase）

```python
class StudentDatabase:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
```

全ゲームで共通の就活生プールを保持。`get_random_students(count)`で指定人数をランダム取得。

### 2. モード遷移とトランジション

```python
# InterviewScene.set_mode()
def set_mode(self, mode: str, transition_es_index=None, es_rect=None):
    if mode == ViewMode.ES_CHECK and transition_es_index is not None:
        # アニメーション付き遷移
        self.transition.start(transition_es_index, es_rect)
        self.current_mode = ViewMode.TRANSITIONING
    elif mode == ViewMode.OVERVIEW and self.current_mode == ViewMode.ES_CHECK:
        # 逆方向アニメーション
        self.transition.start_reverse(...)
```

### 3. 透視投影変換（ES表示）

机の上のESは`apply_perspective_transform()`で台形変形され、奥行き感を表現：
```python
# 上辺が狭く、下辺が広い台形に変形
perspective_ratio = 0.45  # 上部を45%縮小
```

### 4. イベント処理フロー

```python
# GameApp.handle_events()
for event in pygame.event.get():
    if event.type == pygame.QUIT:
        self.running = False
    else:
        self.scene_manager.current_scene.handle_event(event)

# InterviewScene.handle_event()
def handle_event(self, event):
    # 質問ウィンドウのテキスト入力を優先処理
    if self.current_mode == ViewMode.QUESTION_SELECT:
        if question_layer.popup_window.handle_event(event):
            return
    
    # マウスクリック
    if event.type == pygame.MOUSEBUTTONDOWN:
        current_layer.handle_click(event.pos)
    
    # キーボード（ESCで戻る）
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE:
            # モード切り替え or ラウンド終了
```

---

## 企業マッチ度計算

```python
# config.py
COMPANY_MATCH_TABLE = {
    "IT":           {IT: 100, Manufacturing: 30, Trading: 20, Finance: 10, Service: 40},
    "Manufacturing":{IT: 20,  Manufacturing: 100, Trading: 40, Finance: 10, Service: 30},
    # ...
}

# CompanyLogic.calculate_affinity()
def calculate_affinity(self, student: Student) -> int:
    desired = student.attributes.get("desired_company")
    return COMPANY_MATCH_TABLE[desired].get(self.company_type, 50)
```

就活生の希望業種と、プレイヤーの会社（デフォルト: IT）のマッチ度を計算。

---

## ファイル構成

```
SE/
├── main.py                    # エントリーポイント、GameAppクラス
├── scene_manager.py           # シーン切り替え管理
├── config.py                  # 設定値、色、フォント、企業マッチテーブル
│
├── models/                    # データモデル
│   ├── student.py             # 就活生クラス
│   ├── entry_sheet.py         # ESクラス（履歴書画像生成）
│   ├── question.py            # 質問クラス
│   ├── conversation_log.py    # 会話ログクラス
│   ├── company_logic.py       # マッチ度計算
│   └── speaker_type.py        # 発言者タイプEnum
│
├── database/
│   └── student_database.py    # 就活生データベース（シングルトン）
│
├── game_logic/
│   └── interview_session.py   # 面接セッション管理
│
├── scenes/                    # シーンクラス
│   ├── base_scene.py          # 基底クラス
│   ├── title_scene.py         # タイトル画面
│   ├── interview_scene.py     # メイン面接画面
│   └── result_scene.py        # 結果画面
│
├── ui_layers/                 # UIレイヤー（InterviewScene用）
│   ├── ui_layer.py            # 基底クラス
│   ├── overview_layer.py      # 俯瞰画面
│   ├── es_view_layer.py       # ES詳細画面
│   ├── question_mode_layer.py # 質問選択画面
│   └── question_window.py     # 質問ポップアップ
│
├── ui/                        # 汎用UIコンポーネント
│   ├── button.py              # ボタン
│   ├── text_area.py           # テキストエリア
│   └── text_input.py          # テキスト入力
│
├── utils/                     # ユーティリティ
│   ├── perspective_transform.py  # 透視投影変換
│   └── transition.py          # ESトランジションアニメーション
│
├── 机.png                     # 机の画像
├── 面接官.png                 # 面接官の足画像
├── class.puml                 # PlantUMLクラス図
└── requirements.txt           # 依存パッケージ
```

---

## 拡張ポイント

### AI統合の想定箇所

1. **質問応答生成** (`interview_session._generate_response()`)
   - 現在はランダムな定型文を返却
   - LLMを使って就活生の属性に基づく応答生成が可能

2. **カスタム質問評価** (`question_window.on_send()`)
   - 自由入力された質問文を解析
   - 質問の質によってAPコストを動的に変更など

3. **脱落判定** (`interview_scene.handle_event()` ESCキー処理)
   - 現在はランダム脱落
   - 会話ログに基づいたAI判定が可能

4. **マッチ度計算** (`result_scene._calculate_results()`)
   - 現在は固定テーブル参照
   - 面接内容を加味した動的スコアリングが可能

---

## 実行方法

```bash
# 依存パッケージインストール
pip install -r requirements.txt

# ゲーム起動
python main.py
```

**操作方法:**
- スペースキー: タイトル開始 / 結果からタイトルに戻る
- マウスクリック: ES選択、ボタン操作、質問選択
- ESCキー: 画面を戻る / ラウンド終了

