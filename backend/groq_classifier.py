import os
import logging
import aiohttp
import json
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class GroqClassifier:
    """FREE Classification using Groq LLaMA models"""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY or EMERGENT_LLM_KEY not found")
        
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile"  # FREE, fast, accurate
        logger.info("Groq Classifier initialized (FREE LLaMA 3.3 70B)")
    
    async def classify_domain(self, transcript_text: str):
        """Detect domain using FREE Groq LLaMA"""
        try:
            prompt = f"""Analyze this conversation and classify its domain.

Transcript:
{transcript_text[:2000]}

Return ONLY one of:
- Courtroom Discussion
- Parliamentary Debate
- Legal Consultation
- Business Meeting
- General Conversation

Domain:"""
            
            response = await self._call_groq(prompt, max_tokens=20)
            domain = response.strip()
            logger.info(f"Domain: {domain}")
            return domain
            
        except Exception as e:
            logger.error(f"Domain classification failed: {str(e)}")
            return "General Conversation"
    
    async def classify_speaker_roles(self, speaker_segments, domain: str):
        """Classify speaker roles using FREE Groq LLaMA"""
        try:
            speakers_text = {}
            for segment in speaker_segments:
                speaker_id = segment['speaker_id']
                if speaker_id not in speakers_text:
                    speakers_text[speaker_id] = []
                speakers_text[speaker_id].append(segment['text'])
            
            roles = {}
            for speaker_id, texts in speakers_text.items():
                combined_text = " ".join(texts[:3])[:500]
                
                prompt = f"""Context: {domain}

Speaker's dialogue:
{combined_text}

Classify this speaker's role. Choose from:
Courtroom: Judge, Lawyer, Prosecutor, Defense Attorney, Witness
Parliamentary: Member of Parliament, Speaker, Minister
General: Participant, Moderator

Role:"""
                
                try:
                    response = await self._call_groq(prompt, max_tokens=10)
                    roles[speaker_id] = response.strip()
                except:
                    roles[speaker_id] = "Participant"
            
            logger.info(f"Classified {len(roles)} roles")
            return roles
            
        except Exception as e:
            logger.error(f"Role classification failed: {str(e)}")
            return {seg['speaker_id']: "Participant" for seg in speaker_segments}
    
    async def _call_groq(self, prompt: str, max_tokens: int = 100):
        """Call Groq API (FREE)"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.0,
                    "max_tokens": max_tokens
                }
                
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                async with session.post(self.api_url, json=payload, headers=headers, timeout=30) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        raise Exception(f"Groq API error: {error_text}")
                    
                    result = await response.json()
                    return result['choices'][0]['message']['content']
        
        except Exception as e:
            logger.error(f"Groq API call failed: {str(e)}")
            raise
