import os
import logging
from typing import Optional
from google import genai
from google.genai import types
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_single_panel_image(prompt: str, model_id: str = "gemini-2.5-flash-image") -> Optional[bytes]:
    load_dotenv()
    
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    if not project_id:
        logger.error("Error: GOOGLE_CLOUD_PROJECT environment variable is not set.")
        return None

    try:
        # Vertex AI クライアント初期化
        client = genai.Client(vertexai=True, project=project_id, location="global")
        
        logger.info(f"Generating image with model {model_id}...")
        
        full_prompt = f"American comic book style illustration, vibrant colors, Marvel style, high detail: {prompt}"
        
        # モデル呼び出し
        response = client.models.generate_content(
            model=model_id,
            contents=full_prompt,
            config=types.GenerateContentConfig(
                response_modalities=['IMAGE'],
                image_config=types.ImageConfig(aspect_ratio="1:1"), # 正方形(1:1)
            ),
        )

        # レスポンスから画像パートを抽出
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    return part.inline_data.data

        logger.warning("No image data returned in the response.")
        return None

    except Exception as e:
        logger.error(f"An error occurred during image generation: {e}")
        return None