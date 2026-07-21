# Baby Avengers - プロジェクト概要

## 1. プロジェクト概要
日常の育児ログ（「離乳食を飛ばしてパパの顔にヒットした」など）を入力すると、AIが劇的なアメコミ（Marvel/MCU）スタイルやスター・ウォーズ風の**「ハイブリッドAI 4コマ漫画」**へと自動変換するエンタメWebアプリ。

---

## 2. システム構成（アーキテクチャ）
API制限回避と高速・高品質な出力を両立するため、**ローカルLLM**と**クラウド画像生成モデル**を組み合わせたハイブリッド構成を採用。

*   **フロントエンド / Web UI:** Streamlit (`app.py`)
*   **ストーリー生成（テキスト・プロンプト設計）:** Ollamaローカル環境 (`gemma4:e2b`) 
    *   *メリット:* 無制限・高速・無料・APIキーエラーの心配なし
    *   *出力形式:* Pydantic を使用した厳格なJSON構造化データ (`BabyAvengersComic`)
*   **画像生成 (作画):** Google Cloud Vertex AI (`gemini-2.5-flash-image`)
    *   *モデル:* `gemini-2.5-flash-image`
    *   *認証:* Google Cloud サービスアカウント JSONキー (`service_account.json`)

---

## 3. ディレクトリ構成
```text
baby-avengers/
├── .env                       # 環境変数 (GOOGLE_CLOUD_PROJECT, GOOGLE_APPLICATION_CREDENTIALS)
├── service_account.json       # Google Cloud サービスアカウントキー (GCP認証用)
├── core_agent.py              # Ollamaを用いたアメコミストーリー(JSON)生成モジュール
├── image_generator.py         # Vertex AIを用いた画像生成モジュール
├── app.py                     # StreamlitメインUIアプリ
└── requirements.txt           # 依存ライブラリ一覧