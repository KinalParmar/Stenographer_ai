import re
import logging
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import uuid

load_dotenv()
logger = logging.getLogger(__name__)

class WorkingShorthandEngine:
    """Shorthand engine that actually works - uses Emergent LLM key"""
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        self.api_key = api_key
        self.engine_type = "openai-gpt"
        logger.info("✅ Shorthand Engine initialized (Emergent key)")
    
    async def convert_to_pitman_technical(self, text: str) -> str:
        """Generate technical Pitman breakdown using GPT"""
        try:
            if not self.api_key:
                return self._fallback_pitman(text)
            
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

Breakdown for: "{text[:100]}\""""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are a Pitman shorthand expert."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            breakdown = response.strip()
            if '=' not in breakdown:
                breakdown = f'"{text[:30]}..." = {breakdown}'
            
            return breakdown
            
        except Exception as e:
            logger.error(f"Pitman generation failed: {str(e)}")
            return self._fallback_pitman(text)
    
    def _fallback_pitman(self, text: str) -> str:
        """Fallback Pitman"""
        return f'"{text[:50]}..." = [Technical breakdown: phonetic strokes + vowel indicators]'
    
    def convert_to_gregg(self, text: str) -> str:
        """Gregg phonetic (offline, always works)"""
        try:
            text = text.lower().strip()
            
            replacements = {
                r'\\bthe\\b': 'th', r'\\band\\b': 'n', r'\\bof\\b': 'v',
                r'\\bto\\b': 't', r'\\bfor\\b': 'f', r'\\bin\\b': 'n',
                r'\\bis\\b': 's', r'\\byou\\b': 'u', r'\\bhave\\b': 'hv',
                r'\\byour\\b': 'ur', r'\\bhonor\\b': 'hnr', r'\\bcourt\\b': 'crt',
                r'\\bjudge\\b': 'jdg', r'\\bobject\\b': 'obj',
                r'tion\\b': 'shn', r'ing\\b': 'ng', r'ed\\b': 'd',
            }
            
            for pattern, replacement in replacements.items():
                text = re.sub(pattern, replacement, text)
            
            text = re.sub(r'([^aeiou])\\1', r'\\1', text)
            text = re.sub(r'ck', 'k', text)
            
            return text
            
        except Exception as e:
            logger.error(f"Gregg conversion failed: {str(e)}")
            return text
    
    async def generate_shorthand(self, text: str):
        """Generate both Pitman technical + Gregg phonetic"""
        pitman = await self.convert_to_pitman_technical(text)
        gregg = self.convert_to_gregg(text)
        
        return {
            "pitman": pitman,
            "gregg": gregg
        }
