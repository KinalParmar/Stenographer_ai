import logging
import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class GroqPitmanGenerator:
    """FREE Pitman generation using Groq LLaMA"""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY or EMERGENT_LLM_KEY not found")
        
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile"
        logger.info("Groq Pitman Generator initialized (FREE)")
    
    async def generate_technical_breakdown(self, text: str) -> str:
        """Generate technical Pitman using FREE Groq"""
        try:
            prompt = f"""Generate DETAILED TECHNICAL Pitman shorthand breakdown.

Text: "{text}"

Format EXACTLY like:
"word" = ch-stroke(heavy \\, 60° down-right) + o-dash(-, 2nd-place after ch) + r-hook(⌢, final) + n-stroke(light /, 60° up-right) + i-dot(·, 1st-place before n)

RULES:
1. Phoneme breakdown
2. Stroke type + weight + angle + symbol
3. Vowel positions (1st/2nd/3rd-place)
4. Separate with +
5. Separate words with |

Breakdown for: "{text[:100]}"""
            
            response = await self._call_groq(prompt, max_tokens=500)
            
            breakdown = response.strip()
            if '=' not in breakdown:
                breakdown = f'"{text[:30]}..." = {breakdown}'
            
            return breakdown
            
        except Exception as e:
            logger.error(f"Pitman generation failed: {str(e)}")
            return self._fallback_technical(text)
    
    async def _call_groq(self, prompt: str, max_tokens: int = 500):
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
            logger.error(f"Groq call failed: {str(e)}")
            raise
    
    def _fallback_technical(self, text: str) -> str:
        """Fallback technical breakdown"""
        return f'"{text[:50]}..." = [Technical breakdown - processing]'
