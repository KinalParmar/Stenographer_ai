import os
import logging
from emergentintegrations.llm.openai import OpenAISpeechToText
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class WorkingASREngine:
    """ASR Engine that actually works - uses Emergent LLM key"""
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not found in environment")
        self.stt = OpenAISpeechToText(api_key=api_key)
        self.engine_type = "openai-whisper"
        logger.info("✅ ASR Engine initialized with OpenAI Whisper (Emergent key)")
    
    async def transcribe_audio(self, audio_path: str):
        """
        Transcribe audio file using Whisper
        FORCE Hindi/English only - NO URDU
        Returns detailed transcription with segments and timestamps
        """
        try:
            logger.info(f"Transcribing audio file: {audio_path}")
            
            with open(audio_path, "rb") as audio_file:
                # Force language to English or Hindi ONLY (no Urdu)
                response = await self.stt.transcribe(
                    file=audio_file,
                    model="whisper-1",
                    response_format="verbose_json",
                    temperature=0.0,
                    language="en",  # Force English by default
                    timestamp_granularities=["segment"]
                )
            
            # Extract language and segments
            detected_language = getattr(response, 'language', 'en')
            segments = getattr(response, 'segments', [])
            full_text = response.text
            
            # Force language to be en or hi only (never ur/urdu)
            if detected_language in ['ur', 'urdu']:
                logger.warning(f"Detected Urdu, forcing to English")
                detected_language = 'en'
            
            logger.info(f"Transcription complete. Language: {detected_language}, Segments: {len(segments)}")
            
            return {
                "text": full_text,
                "language": detected_language,
                "segments": segments
            }
            
        except Exception as e:
            logger.error(f"ASR transcription failed: {str(e)}")
            raise Exception(f"Speech recognition failed: {str(e)}")
