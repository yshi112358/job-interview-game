# 就活面接ゲーム

Pygameを使用した就活面接シミュレーションゲームです。

## ゲーム内容

記憶喪失で自身の会社を何も知らないプレイヤーは突然就活生を採用することになりました。
プレイヤーは面接官となり就活生を採用する立場です。

## ゲームの流れ

1. ゲーム開始時に就活生4人とそれぞれ対応するESが表示されます
2. プレイヤーは以下の選択肢を取ることができます：
   - 全員への質問
   - 個人への質問
   - ESの確認
3. 質問にはコスト（アクションポイント）がかかります
4. 面接は3回行われ、各回で1人ずつ落とされます
5. 最終的な結果は残った就活生の企業マッチ度で決まります

## インストール方法

```bash
pip install -r requirements.txt
```

## 実行方法

```bash
python main.py
```

## 操作方法

- **スペースキー**: タイトル画面でゲーム開始、結果画面でタイトルに戻る
- **マウスクリック**: UI要素の操作
- **ESCキー**: オーバービューモードに戻る、またはラウンド終了

## プロジェクト構造

```
SE/
├── main.py                 # ゲームエントリーポイント
├── scene_manager.py        # シーンマネージャー
├── config.py              # 設定ファイル
├── models/                # データモデル
│   ├── student.py
│   ├── entry_sheet.py
│   ├── conversation_log.py
│   ├── question.py
│   ├── company_logic.py
│   └── speaker_type.py
├── database/              # データベース
│   └── student_database.py
├── game_logic/            # ゲームロジック
│   └── interview_session.py
├── scenes/                # シーン
│   ├── base_scene.py
│   ├── title_scene.py
│   ├── interview_scene.py
│   └── result_scene.py
├── ui_layers/             # UIレイヤー
│   ├── ui_layer.py
│   ├── overview_layer.py
│   ├── es_view_layer.py
│   ├── question_mode_layer.py
│   └── question_window.py
└── ui/                    # UIコンポーネント
    ├── button.py
    └── text_area.py
```

## クラス設計

PlantUMLのクラス図（`class.puml`）を参考に設計されています。

### 主要クラス

- **GameApp**: ゲームのメインクラス
- **SceneManager**: シーンを管理するクラス
- **StudentDatabase**: 就活生のデータベース（シングルトン）
- **InterviewSession**: 面接セッションを管理
- **BaseScene**: シーンの基底クラス
- **UILayer**: UIレイヤーの基底クラス

