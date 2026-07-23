import streamlit as st
import ollama
from pydantic import BaseModel, Field
from PIL import Image
import io
import json
import zipfile
from typing import List, Optional

# 画像生成モジュールのインポート
from image_generator import generate_single_panel_image


# --- Pydantic データモデル定義 ---

class VocabularyItem(BaseModel):
    word: str = Field(description="英語の単語または熟語。")
    meaning: str = Field(description="日本語の意味。")
    note: Optional[str] = Field(default=None, description="TOEICでの補足知識や関連表現（例: 『Part 7頻出』など）。")

# --- Pydantic データモデル定義 ---

class ComicPanel(BaseModel):
    panel_number: int = Field(description="1から4までのコマ番号")
    narration: str = Field(description="MCUやStar Wars風の英語ナレーション。")
    narration_ja: str = Field(description="ナレーションの日本語訳。")
    dialogue: str = Field(description="登場人物の英語台詞または擬音語。")
    dialogue_ja: str = Field(description="台詞の日本語訳。")
    # ネストを解除し、文字列のリストに変更（"単語: 日本語の意味" の形式で受け取る）
    key_vocabulary: List[str] = Field(
        description="このコマの重要な英語単語や熟語（1〜3個）。形式は『英語単語: 日本語の意味 (TOEIC補足)』とすること。例: ['critical hit: クリティカルヒット', 'conquer: 克服する']"
    )
    image_description_prompt: str = Field(description="アメコミスタイルの詳細な英語イラスト描画プロンプト。")

class BabyAvengersComic(BaseModel):
    title: str = Field(description="映画（MCU/Star Wars）のタイトルのような英語タイトル。")
    title_ja: str = Field(description="タイトルの日本語訳。")
    panels: List[ComicPanel] = Field(description="正確に4コマ分のシーケンスデータ。")

# --- TOEICレベル定義辞書 ---

ENGLISH_LEVELS = {
    "初級 (TOEIC 470レベル)": {
        "description": "Short, simple sentences using basic everyday vocabulary (A2/B1 level). Easy grammar.",
        "target": "Elementary / Basic English"
    },
    "中級 (TOEIC 600レベル)": {
        "description": "Medium-length sentences with business and daily vocabulary commonly found in TOEIC Part 3/4 (B1/B2 level).",
        "target": "Intermediate English"
    },
    "上級 (TOEIC 730〜860)": {
        "description": "Longer, complex sentences using advanced TOEIC Part 7 vocabulary, formal expressions, and sophisticated grammar (B2/C1 level).",
        "target": "Advanced Business English"
    },
    "最上級 (TOEIC 900+ / Heroic Classic)": {
        "description": "Highly dramatic, epic comic style with advanced vocabulary, vivid metaphors, complex rhetoric, and native-level flair (C1/C2 level).",
        "target": "Expert / Master English"
    }
}


# --- Ollama コアロジック（ストーリー作成）---

def generate_comic_with_ollama(diary_input: str, english_level_key: str) -> BabyAvengersComic:
    level_info = ENGLISH_LEVELS[english_level_key]
    
    system_instruction = f"""
    You are a legendary Marvel / Star Wars comic book writer and creative director, as well as an expert English language instructor preparing students for TOEIC.
    Your mission is to transform everyday baby milestones into an EPIC 4-panel superhero or space-opera comic strip.
    
    [STRICT ENGLISH LEVEL RULE]
    Target English Level: {level_info['target']}
    Constraint Guidelines: {level_info['description']}
    
    Adjust sentence length, syntax, and vocabulary difficulty in narration and dialogue to match this target level.
    
    [KEY VOCABULARY RULE]
    For each panel, you MUST extract 1 to 3 key words or idioms used in the narration or dialogue into the `key_vocabulary` array.
    Format each item strictly as "word/idiom: Japanese meaning (TOEIC note)".
    Example: ["critical hit: クリティカルヒット", "conquer: 克服する (TOEIC頻出)"]
    DO NOT leave key_vocabulary empty.
    """

    user_prompt = f"""Transform this Japanese baby diary log into a 4-panel epic comic story with Japanese translations and key vocabulary list.

Diary Log:
{diary_input}

Remember to stick to the English proficiency requirement: {english_level_key} ({level_info['description']})"""

    response = ollama.chat(
        model='gemma4:e2b',  # ※お使いのモデル名に合わせます
        messages=[
            {'role': 'system', 'content': system_instruction},
            {'role': 'user', 'content': user_prompt}
        ],
        format=BabyAvengersComic.model_json_schema(),
        options={'temperature': 0.7}
    )

    json_string = response['message']['content']
    return BabyAvengersComic.model_validate_json(json_string)

# --- 補助関数: 画像一括ZIP作成 ---

def create_images_zip(panels: List[ComicPanel], images_dict: dict) -> bytes:
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for panel in panels:
            p_num = panel.panel_number
            if p_num in images_dict and images_dict[p_num]:
                zip_file.writestr(f"panel_{p_num}.png", images_dict[p_num])
    return zip_buffer.getvalue()


# --- Streamlit UI 設定 ---

st.set_page_config(
    page_title="BABY AVENGERS AI",
    page_icon="🦸‍♂️",
    layout="wide"
)

# アメコミ風カスタムCSS
st.markdown("""
<style>
    .stApp {
        background-color: #f4f1ea;
    }
    .comic-title {
        font-family: 'Impact', sans-serif;
        font-size: 3rem;
        color: #e63946;
        text-shadow: 2px 2px #000000;
        text-align: center;
        margin-bottom: 20px;
    }
    .panel-card {
        background-color: #ffffff;
        border: 4px solid #000000;
        box-shadow: 6px 6px 0px #000000;
        padding: 15px;
        border-radius: 8px;
        margin-bottom: 20px;
    }
    .narration-box {
        background-color: #fff3bf;
        border: 2px solid #000000;
        padding: 8px;
        font-weight: bold;
        font-size: 0.95rem;
        margin-bottom: 10px;
    }
    .dialogue-box {
        background-color: #e7f5ff;
        border: 2px dashed #000000;
        padding: 10px;
        border-radius: 12px;
        font-style: italic;
        font-weight: bold;
        margin-top: 10px;
        margin-bottom: 10px;
        text-align: center;
    }
    .vocab-box {
        background-color: #f1f3f5;
        border: 1px solid #ced4da;
        border-radius: 6px;
        padding: 8px 12px;
        margin-top: 10px;
        font-size: 0.85rem;
    }
    .vocab-item {
        margin-bottom: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ヘッダー
st.markdown("<h1 class='comic-title'>⚡ BABY AVENGERS AI ⚡</h1>", unsafe_allow_html=True)
st.caption("〜 育児ログをMCU & Star Wars風のアメコミ4コマに変換 〜")

# サイドバー：設定エリア
st.sidebar.header("⚙️ 設定")
selected_level = st.sidebar.selectbox(
    "🎯 英語難易度 (TOEIC目安)",
    options=list(ENGLISH_LEVELS.keys()),
    index=1  # デフォルト：中級 (TOEIC 600レベル)
)
st.sidebar.caption(f"💡 **説明:** {ENGLISH_LEVELS[selected_level]['description']}")

# 入力フォーム
with st.form("diary_form"):
    default_text = "スプーンを使って上手に離乳食を食べようとしたが、勢い余って人参のペーストが壁とパパの顔にクリティカルヒットした。本人は満足そうに笑っている。"
    user_input = st.text_area("育児イベント・ログを入力してください（日本語）:", value=default_text, height=100)
    submit_button = st.form_submit_button("🦸‍♂️ 4コマアメコミを生成する！", use_container_width=True)

# セッション状態の初期化
if 'comic_story' not in st.session_state:
    st.session_state['comic_story'] = None
if 'panel_images' not in st.session_state:
    st.session_state['panel_images'] = {}

# 生成処理
if submit_button and user_input:
    # 状態のリセット
    st.session_state['comic_story'] = None
    st.session_state['panel_images'] = {}

    # 1. Ollama でストーリー（テキスト）を生成
    with st.spinner(f"1/2: ローカルAI (Ollama) が [{selected_level}] レベルでストーリーを執筆中..."):
        try:
            comic = generate_comic_with_ollama(user_input, selected_level)
            st.session_state['comic_story'] = comic
        except Exception as e:
            st.error(f"ストーリー生成エラー: {e}")
            st.stop()

    # 2. Vertex AI で4コマ分の画像を生成
    comic = st.session_state['comic_story']
    with st.spinner("2/2: Vertex AI がアメコミイラストを制作中..."):
        for panel in comic.panels:
            image_bytes = generate_single_panel_image(panel.image_description_prompt)
            if image_bytes:
                st.session_state['panel_images'][panel.panel_number] = image_bytes

# 結果表示
if st.session_state['comic_story']:
    comic: BabyAvengersComic = st.session_state['comic_story']
    images_dict = st.session_state['panel_images']

    st.markdown("---")
    st.markdown(f"<h2 style='text-align: center; color: #1d3557;'>🎬 EPISODE: {comic.title}</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align: center; color: #6c757d; font-weight: bold;'>（邦題：{comic.title_ja}）</p>", unsafe_allow_html=True)
    st.write("")

    col1, col2 = st.columns(2)
    cols = [col1, col2, col1, col2]

    for idx, panel in enumerate(comic.panels):
        with cols[idx]:
            st.markdown('<div class="panel-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="narration-box">📖 PANEL {panel.panel_number}: {panel.narration}</div>', unsafe_allow_html=True)
            
            # 画像の表示
            p_num = panel.panel_number
            if p_num in images_dict and images_dict[p_num]:
                img = Image.open(io.BytesIO(images_dict[p_num]))
                st.image(img, use_container_width=True)
            else:
                st.warning(f"⚠️ Panel {p_num} の画像生成に失敗しました")

            # 💬 台詞の表示
            st.markdown(f'<div class="dialogue-box">💬 "{panel.dialogue}"</div>', unsafe_allow_html=True)
            
            # 🔑 キー語彙・熟語セクション（修正版表示ロジック）
            if panel.key_vocabulary:
                st.markdown('<div class="vocab-box"><b>🔑 Key Vocabulary & Idioms:</b>', unsafe_allow_html=True)
                for item in panel.key_vocabulary:
                    # ":" や "：" で単語と意味を分解して綺麗に描画
                    if ":" in item or "：" in item:
                        delimiter = ":" if ":" in item else "："
                        parts = item.split(delimiter, 1)
                        word = parts[0].strip()
                        meaning = parts[1].strip()
                        st.markdown(f"<div class='vocab-item'>・ <b>{word}</b>: {meaning}</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div class='vocab-item'>・ {item}</div>", unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
                st.write("")

            # 日本語訳トグル（アコーディオン）
            with st.expander("🌐 全文日本語訳を見る"):
                st.markdown(f"**ナレーション:** {panel.narration_ja}")
                st.markdown(f"**台詞:** {panel.dialogue_ja}")

            # Visual Prompt（デバッグ・確認用）
            with st.expander("🎨 Visual Prompt の詳細"):
                st.caption(panel.image_description_prompt)

            st.markdown('</div>', unsafe_allow_html=True)

    # 成果物ダウンロードエリア
    st.markdown("---")
    st.subheader("📦 成果物のダウンロード")
    
    dl_col1, dl_col2 = st.columns(2)
    
    with dl_col1:
        json_data = comic.model_dump_json(indent=2)
        st.download_button(
            label="📄 ストーリーデータ (JSON) を保存",
            data=json_data,
            file_name=f"baby_avengers_{comic.title.replace(' ', '_').lower()}.json",
            mime="application/json",
            use_container_width=True
        )

    with dl_col2:
        if images_dict:
            zip_bytes = create_images_zip(comic.panels, images_dict)
            st.download_button(
                label="🖼️ 全コマ画像 (ZIP) を保存",
                data=zip_bytes,
                file_name=f"baby_avengers_images.zip",
                mime="application/zip",
                use_container_width=True
            )
