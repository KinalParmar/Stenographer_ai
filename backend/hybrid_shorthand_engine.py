import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class HybridShorthandEngine:
    """Smart shorthand that uses FREE Groq if available, falls back to OpenAI"""
    
    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.openai_key = os.getenv("EMERGENT_LLM_KEY")
        
        if self.groq_key:
            logger.info("Using FREE Groq for Pitman generation")
            from free_shorthand_engine import FreeShorthandEngine
            self.engine = FreeShorthandEngine()
            self.engine_type = "groq"
        elif self.openai_key:
            logger.info("Using OpenAI GPT for Pitman generation")
            from shorthand_engine_v4 import ShorthandEngineV4
            self.engine = ShorthandEngineV4()
            self.engine_type = "openai"
        else:
            # Fallback to offline Gregg only
            logger.warning("No API key - using offline Gregg only")
            from free_shorthand_engine import FreeShorthandEngine
            self.engine = FreeShorthandEngine()
            self.engine_type = "offline"
        
        logger.info(f"Shorthand Engine initialized: {self.engine_type}")
    
    async def generate_shorthand(self, text: str):
        return await self.engine.generate_shorthand(text)
