import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class HybridClassifier:
    """Smart classifier that uses FREE Groq if available, falls back to OpenAI"""
    
    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.openai_key = os.getenv("EMERGENT_LLM_KEY")
        
        if self.groq_key:
            logger.info("Using FREE Groq LLaMA for classification")
            from groq_classifier import GroqClassifier
            self.engine = GroqClassifier()
            self.engine_type = "groq"
        elif self.openai_key:
            logger.info("Using OpenAI GPT via Emergent LLM key")
            from classifier_engine import ClassifierEngine
            self.engine = ClassifierEngine()
            self.engine_type = "openai"
        else:
            raise ValueError("No API key found. Please add GROQ_API_KEY (free) or EMERGENT_LLM_KEY")
        
        logger.info(f"Classifier initialized: {self.engine_type}")
    
    async def classify_domain(self, transcript_text: str):
        return await self.engine.classify_domain(transcript_text)
    
    async def classify_speaker_roles(self, speaker_segments, domain: str):
        return await self.engine.classify_speaker_roles(speaker_segments, domain)
