import os
import logging
import aiohttp
import json
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class GroqASREngine:
    """FREE Speech Recognition using Groq Whisper API"""
    
    def __init__(self):
        # Groq API key (FREE tier available)
        self.api_key = os.getenv("GROQ_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY or EMERGENT_LLM_KEY not found")
        
        self.api_url = "https://api.groq.com/openai/v1/audio/transcriptions"
        logger.info("Groq ASR Engine initialized (FREE tier)")
    
    async def transcribe_audio(self, audio_path: str):
        """
        Transcribe audio using Groq's FREE Whisper API
        95%+ accuracy, FREE tier, English/Hindi support
        """
        try:
            logger.info(f"Transcribing with Groq Whisper (FREE): {audio_path}")
            
            # Prepare multipart form data
            async with aiohttp.ClientSession() as session:
                with open(audio_path, 'rb') as audio_file:
                    form = aiohttp.FormData()
                    form.add_field('file', audio_file, 
                                 filename=os.path.basename(audio_path),
                                 content_type='audio/mpeg')
                    form.add_field('model', 'whisper-large-v3')  # Best free model
                    form.add_field('response_format', 'verbose_json')
                    form.add_field('language', 'en')  # Force English (not Urdu)
                    form.add_field('temperature', '0.0')
                    
                    headers = {
                        'Authorization': f'Bearer {self.api_key}'
                    }
                    
                    async with session.post(self.api_url, data=form, headers=headers, timeout=300) as response:
                        if response.status != 200:
                            error_text = await response.text()
                            raise Exception(f"Groq API error: {error_text}")
                        
                        result = await response.json()
            
            # Extract segments and language
            full_text = result.get('text', '')
            segments = result.get('segments', [])
            detected_language = result.get('language', 'en')
            
            # FORCE English/Hindi only (NO URDU)
            if detected_language in ['ur', 'urdu']:
                logger.warning("Detected Urdu, forcing to English")
                detected_language = 'en'
            
            logger.info(f"Groq transcription complete. Language: {detected_language}, Segments: {len(segments)}")
            
            return {
                "text": full_text,
                "language": detected_language,
                "segments": segments
            }
            
        except Exception as e:
            logger.error(f"Groq ASR failed: {str(e)}")
            raise Exception(f"FREE speech recognition failed: {str(e)}")
