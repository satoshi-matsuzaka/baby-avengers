import os
import time
import logging
from typing import Optional
from google import genai
from google.genai import types
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_single_panel_image(
    prompt: str, 
    model_id: str = "gemini-2.5-flash-image", 
    max_retries: int = 5  # 5回まで粘り強くリトライ
) -> Optional[bytes]:
    load_dotenv()
    
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("GCP_PROJECT") or "baby-avengers"
    if not project_id:
        logger.error("Error: Project ID environment variable is not set.")
        return None

    full_prompt = f"American comic book style illustration, vibrant colors, Marvel style, high detail: {prompt}"

    for attempt in range(1, max_retries + 1):
        try:
            client = genai.Client(vertexai=True, project=project_id, location="global")
            
            logger.info(f"Generating image with model {model_id} (Attempt {attempt}/{max_retries})...")
            
            response = client.models.generate_content(
                model=model_id,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    response_modalities=['IMAGE'],
                    image_config=types.ImageConfig(aspect_ratio="1:1"),
                ),
            )

            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if part.inline_data:
                        return part.inline_data.data

            logger.warning("No image data returned in the response.")
            return None

        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                wait_time = attempt * 5  # 5秒, 10秒, 15秒, 20秒... としっかり待機
                logger.warning(f"429 Rate limit hit. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                logger.error(f"An error occurred during image generation: {e}")
                break

    return None
