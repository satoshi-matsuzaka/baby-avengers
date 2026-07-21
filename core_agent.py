import sys
import ollama
from pydantic import BaseModel, Field

# 1コマ分のデータを定義するPydanticモデル
class ComicPanel(BaseModel):
    panel_number: int = Field(description="The order of the panel (1 to 4)")
    narration: str = Field(description="Dramatic, American comic-style narration in English.")
    dialogue: str = Field(description="Exaggerated and funny dialogue or sound effects in English. If no one speaks, describe the visual sound effect like 'BOOM!' or 'CRASH!'")
    image_description_prompt: str = Field(description="Detailed prompt for generating an American comic-style illustration.")

# 4コマ漫画全体のデータを定義するPydanticモデル
class BabyAvengersComic(BaseModel):
    title: str = Field(description="A catchy, dramatic title for this episode (MCU or Star Wars style)")
    panels: list[ComicPanel] = Field(description="Exactly 4 sequential panels representing the story")

def generate_comic_story(diary_input: str) -> BabyAvengersComic:
    """Ollamaを呼び出し、入力された日記をアメコミ風4コマのJSONデータに変換する"""

    system_instruction = """
    You are a professional American comic book (Marvel/MCU style) and Star Wars epic writer.
    Your job is to transform a mundane daily baby activity into a dramatic, exaggerated, and hilarious superhero or sci-fi comic strip consisting of EXACTLY 4 panels.
    Translate the core essence of the Japanese input into epic English.
    """

    prompt = f"Transform this baby episode into a 4-panel comic story:\n{diary_input}"

    print("ローカルAI (Ollama) を呼び出し中...")
    try:
        # format に Pydantic モデルの schema を渡すことで構造化出力に対応します
        response = ollama.chat(
            model='gemma4:e2b',  # 入れているモデル名（llama3.2 等）に変更可能
            messages=[
                {'role': 'system', 'content': system_instruction},
                {'role': 'user', 'content': prompt}
            ],
            format=BabyAvengersComic.model_json_schema(),
            options={
                'temperature': 0.7,
            }
        )
        
        # Pydanticモデルにバリデーション＆パース
        json_string = response['message']['content']
        comic_result = BabyAvengersComic.model_validate_json(json_string)
        return comic_result

    except Exception as e:
        print(f"【エラー】Ollamaの呼び出しに失敗しました。Ollamaアプリが起動しているか確認してください。: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # テスト用の育児ログ
    sample_input = "スプーンを使って上手に離乳食を食べようとしたが、勢い余って人参のペーストが壁とパパの顔にクリティカルヒットした。本人は満足そうに笑っている。"
    
    print("--- Baby Avengers AI Agent 起動 (Ollama Mode) ---")
    print(f"入力ログ: {sample_input}\n")
    
    # 実行
    comic_result = generate_comic_story(sample_input)
    
    # 結果の表示
    print(f"🎬 Title: {comic_result.title}\n")
    for panel in comic_result.panels:
        print(f"--- PANEL {panel.panel_number} ---")
        print(f"📖 [Narration]: {panel.narration}")
        print(f"💬 [Dialogue] : {panel.dialogue}")
        print(f"🎨 [Image Prompt]: {panel.image_description_prompt}\n")