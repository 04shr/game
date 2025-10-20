from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
import requests
import logging

# === INITIAL SETUP ===
load_dotenv()  # Load environment variables from .env

app = Flask(__name__)
CORS(app)

# === CONFIGURATION ===
HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "").strip()
MODEL_NAME = os.getenv("STORY_MODEL_NAME", "mosaicml/mpt-7b-storywriter")
API_URL = f"https://api-inference.huggingface.co/models/{MODEL_NAME}"

# === LOGGING ===
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# === HUGGINGFACE QUERY FUNCTION ===
def query_huggingface(payload: dict):
    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_TOKEN}"}
    try:
        resp = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"API Error: {e}, response: {resp.text if 'resp' in locals() else None}")
        return None

# === ROUTES ===
@app.route('/generate_story', methods=['POST'])
def generate_story():
    data = request.json or {}
    user_prompt = data.get('prompt', '').strip()

    if not user_prompt:
        return jsonify({
            "error": "Empty prompt",
            "story": "No story input detected. Please provide a starting point."
        }), 400

    # Check for token
    if not HUGGINGFACE_API_TOKEN:
        story = generate_fallback_story(user_prompt)
        return jsonify({"story": story, "status": "success", "mode": "fallback"})

    full_prompt = f"""You are a creative fiction writer. Continue the story below in a clear, coherent and compelling way.

BEGIN STORY:
{user_prompt}

CONTINUE THE STORY:"""

    payload = {
        "inputs": full_prompt,
        "parameters": {
            "max_new_tokens": 250,
            "temperature": 0.7,
            "top_k": 50,
            "top_p": 0.9,
            "repetition_penalty": 1.1,
            "return_full_text": False
        }
    }

    result = query_huggingface(payload)
    if result and isinstance(result, list) and len(result) > 0:
        story_continuation = result[0].get('generated_text', '').strip()
        if not story_continuation:
            story_continuation = generate_fallback_story(user_prompt)
    else:
        story_continuation = generate_fallback_story(user_prompt)

    # Clean up unfinished sentence
    if story_continuation:
        last_period = story_continuation.rfind('. ')
        if last_period != -1 and last_period < len(story_continuation) - 1:
            story_continuation = story_continuation[:last_period + 1]

    return jsonify({
        "story": story_continuation,
        "status": "success",
        "mode": "api",
        "model_used": MODEL_NAME
    })

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "online",
        "api_configured": bool(HUGGINGFACE_API_TOKEN),
        "model": MODEL_NAME,
        "mode": "api" if HUGGINGFACE_API_TOKEN else "fallback"
    })

# === FALLBACK STORY FUNCTION ===
def generate_fallback_story(prompt: str) -> str:
    prompt_lower = prompt.lower()
    if any(word in prompt_lower for word in ['space','galaxy','star','alien','planet']):
        return "The cosmic winds whispered ancient secrets as nebulas danced in the void..."
    elif any(word in prompt_lower for word in ['cyber','hack','robot','ai','digital','code']):
        return "Lines of code cascaded like digital rain, each algorithm unlocking new realities..."
    elif any(word in prompt_lower for word in ['magic','wizard','spell','dragon','fantasy']):
        return "Ancient runes glowed with forgotten power as the fabric of reality trembled..."
    else:
        return "The adventure took an unexpected turn, weaving through possibilities like a river finding its path..."

# === MAIN ENTRYPOINT ===
if __name__ == '__main__':
    logger.info("="*60)
    logger.info("🚀 AI Story Protocol Backend")
    logger.info("="*60)
    if HUGGINGFACE_API_TOKEN:
        logger.info(f"✓ Running with Hugging Face API, model = {MODEL_NAME}")
    else:
        logger.info("⚡ Running in FALLBACK mode (no API token found)")
    logger.info("Server running on http://127.0.0.1:5001")
    logger.info("="*60)
    app.run(debug=True, host='127.0.0.1', port=5001)