import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class HybridASREngine:
    """Smart ASR that uses FREE Groq if available, falls back to OpenAI"""
    
    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.openai_key = os.getenv("EMERGENT_LLM_KEY")
        
        if self.groq_key:
            logger.info("Using FREE Groq Whisper (95%+ accuracy, no cost)")
            from groq_asr_engine import GroqASREngine
            self.engine = GroqASREngine()
            self.engine_type = "groq"
        elif self.openai_key:
            logger.info("Using OpenAI Whisper via Emergent LLM key")
            from asr_engine import ASREngine
            self.engine = ASREngine()
            self.engine_type = "openai"
        else:
            raise ValueError("No API key found. Please add GROQ_API_KEY (free) or EMERGENT_LLM_KEY")
        
        logger.info(f"ASR Engine initialized: {self.engine_type}")
    
    async def transcribe_audio(self, audio_path: str):
        """Transcribe using available engine"""
        return await self.engine.transcribe_audio(audio_path)
