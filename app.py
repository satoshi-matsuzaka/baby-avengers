import streamlit as st
import ollama
from pydantic import BaseModel, Field

# --- Pydantic データモデル定義 ---

class ComicPanel(BaseModel):
    panel_number: int = Field(description="1から4までのコマ番号")
    narration: str = Field(description="MCUやStar Wars風の大げさで劇的な英語ナレーション。")
    dialogue: str = Field(description="登場人物のコミカルで誇張された英語台詞、または「BOOM!」「CRASH!」などの擬音語。")
    image_description_prompt: str = Field(description="アメコミスタイルの詳細な英語イラスト描画プロンプト。")

class BabyAvengersComic(BaseModel):
    title: str = Field(description="映画（MCU/Star Wars）のタイトルのような英語タイトル。")
    panels: list[ComicPanel] = Field(description="正確に4コマ分のシーケンスデータ。")


# --- Ollama コアロジック ---

def generate_comic_with_ollama(diary_input: str) -> BabyAvengersComic:
    system_instruction = """
    You are a legendary Marvel / Star Wars comic book writer and creative director.
    Your mission is to transform everyday baby milestones or mischievous acts into an EPIC 4-panel superhero or space-opera comic strip.
    All output fields MUST be in English.
    """

    user_prompt = f"Transform this Japanese baby diary log into a 4-panel epic comic story:\n\n{diary_input}"

    response = ollama.chat(
        model='gemma4:e2b',
        messages=[
            {'role': 'system', 'content': system_instruction},
            {'role': 'user', 'content': user_prompt}
        ],
        format=BabyAvengersComic.model_json_schema(),
        options={'temperature': 0.7}
    )

    json_string = response['message']['content']
    return BabyAvengersComic.model_validate_json(json_string)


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
        height: 100%;
    }
    .narration-box {
        background-color: #fff3bf;
        border: 2px solid #000000;
        padding: 8px;
        font-weight: bold;
        font-size: 0.9rem;
        margin-bottom: 10px;
    }
    .dialogue-box {
        background-color: #e7f5ff;
        border: 2px dashed #000000;
        padding: 8px;
        border-radius: 12px;
        font-style: italic;
        margin-top: 10px;
    }
    .img-placeholder {
        background-color: #2b2d42;
        color: #edf2f4;
        padding: 20px;
        border-radius: 4px;
        font-size: 0.8rem;
        font-family: monospace;
        min-height: 120px;
    }
</style>
""", unsafe_allow_html=True)

# ヘッダー
st.markdown("<h1 class='comic-title'>⚡ BABY AVENGERS AI ⚡</h1>", unsafe_allow_html=True)
st.caption("〜 育児ログをMCU & Star Wars風のアメコミ4コマに変換 〜")

# 入力フォーム
with st.form("diary_form"):
    default_text = "スプーンを使って上手に離乳食を食べようとしたが、勢い余って人参のペーストが壁とパパの顔にクリティカルヒットした。本人は満足そうに笑っている。"
    user_input = st.text_area("育児イベント・ログを入力してください（日本語）:", value=default_text, height=100)
    submit_button = st.form_submit_button("🦸‍♂️ 4コマアメコミを生成する！", use_container_width=True)

# 生成処理と結果表示
if submit_button and user_input:
    with st.spinner("ローカルAI (Ollama) がアメコミストーリーを執筆中..."):
        try:
            comic = generate_comic_with_ollama(user_input)

            st.markdown("---")
            st.markdown(f"<h2 style='text-align: center; color: #1d3557;'>🎬 EPISODE: {comic.title}</h2>", unsafe_allow_html=True)
            st.write("")

            # 4コマ漫画の2x2グリッドレイアウト
            col1, col2 = st.columns(2)
            cols = [col1, col2, col1, col2]

            for idx, panel in enumerate(comic.panels):
                with cols[idx]:
                    st.markdown(f"""
                    <div class="panel-card">
                        <div class="narration-box">📖 PANEL {panel.panel_number}: {panel.narration}</div>
                        <div class="img-placeholder">
                            <b>🎨 Visual Prompt:</b><br>{panel.image_description_prompt}
                        </div>
                        <div class="dialogue-box">💬 "{panel.dialogue}"</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")  # 間隔調整

        except Exception as e:
            st.error(f"エラーが発生しました: {e}")
            st.info("Ollamaが起動しているか確認してください (`ollama run qwen2.5`)")