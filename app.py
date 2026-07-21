import io
import random
import streamlit as st
import ollama
from pydantic import BaseModel, Field
from PIL import Image, ImageDraw, ImageFont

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


# --- ローカルアメコミ風プレースホルダー画像生成 ---

def create_comic_panel_image(panel_number: int, prompt_text: str) -> Image.Image:
    """image_description_prompt からアメコミ風のダイナミックなプレースホルダー画像を動的に生成"""
    width, height = 500, 350
    
    # アメコミ風ポップカラーのパレット
    colors = [
        ("#E63946", "#F1FAEE"), # 赤 & 白
        ("#457B9D", "#F1FAEE"), # 青 & 白
        ("#FFB703", "#023047"), # 黄 & 紺
        ("#FB8500", "#023047"), # オレンジ & 紺
    ]
    bg_color, text_color = colors[(panel_number - 1) % len(colors)]

    # ベース画像作成
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # 集中線（Speed lines / Action lines）を描く
    center_x, center_y = width // 2, height // 2
    for i in range(0, 360, 15):
        import math
        rad = math.radians(i)
        x_end = center_x + int(width * math.cos(rad))
        y_end = center_y + int(height * math.sin(rad))
        draw.line([(center_x, center_y), (x_end, y_end)], fill="#000000", width=2)

    # 中央にコマ番号の大きなドットバースト背景を描く
    burst_radius = 80
    draw.ellipse(
        [center_x - burst_radius, center_y - burst_radius, center_x + burst_radius, center_y + burst_radius],
        fill="#FFFFFF", outline="#000000", width=4
    )

    # 黒枠枠線（Outer Border）
    draw.rectangle([0, 0, width - 1, height - 1], outline="#000000", width=8)

    # テキスト描画 (デフォルトフォント使用)
    try:
        font_large = ImageFont.load_default()
    except Exception:
        font_large = None

    # コマ番号テキスト
    panel_text = f"PANEL {panel_number}"
    draw.text((center_x - 30, center_y - 15), panel_text, fill="#000000", font=font_large)

    # プロンプトの先頭数文字を表示
    short_prompt = (prompt_text[:60] + "...") if len(prompt_text) > 60 else prompt_text
    draw.rectangle([10, height - 50, width - 10, height - 10], fill="#000000")
    draw.text((15, height - 42), f"ART PROMPT: {short_prompt}", fill="#FFFFFF", font=font_large)

    return img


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
        text-align: center;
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
    with st.spinner("ローカルAI (Ollama) がアメコミストーリーとイラストを描画中..."):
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
                    st.markdown(f'<div class="panel-card">', unsafe_allow_html=True)
                    st.markdown(f'<div class="narration-box">📖 PANEL {panel.panel_number}: {panel.narration}</div>', unsafe_allow_html=True)
                    
                    # 動的プレースホルダー画像の生成 & 表示
                    panel_img = create_comic_panel_image(panel.panel_number, panel.image_description_prompt)
                    st.image(panel_img, use_container_width=True)
                    
                    st.markdown(f'<div class="dialogue-box">💬 "{panel.dialogue}"</div>', unsafe_allow_html=True)
                    
                    # プロンプト詳細を折りたたみアコーディオンで表示
                    with st.expander("🎨 Visual Prompt の詳細"):
                        st.caption(panel.image_description_prompt)

                    st.markdown('</div>', unsafe_allow_html=True)

        except Exception as e:
            st.error(f"エラーが発生しました: {e}")
            st.info("Ollamaが起動しているか確認してください (`ollama run gemma4:e2b`)")
