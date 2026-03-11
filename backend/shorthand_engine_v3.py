import re
import logging
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import uuid
import aiohttp
from urllib.parse import quote

load_dotenv()
logger = logging.getLogger(__name__)

class ShorthandEngineV3:
    """Generate actual Pitman visual shorthand and Gregg phonetic"""
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        self.api_key = api_key
        self.pitman_service = "https://steno.tu-clausthal.de/Pitman.php"
        logger.info("Enhanced Shorthand Engine V3 initialized")
    
    async def convert_to_pitman_visual(self, text: str) -> str:
        """
        Generate actual visual Pitman shorthand
        Returns URL or reference to visual representation
        """
        try:
            # Encode text
            encoded_text = quote(text)
            pitman_url = f"{self.pitman_service}?text={encoded_text}"
            
            # Test if service is available
            async with aiohttp.ClientSession() as session:
                try:
                    async with session.get(pitman_url, timeout=5) as response:
                        if response.status == 200:
                            # Service is available - return reference
                            logger.info(f"Pitman visual available at: {pitman_url}")
                            return f"🖼️ Visual representation: {pitman_url}"
                except:
                    pass
            
            # Fallback to AI-generated description
            return await self._ai_pitman_description(text)
            
        except Exception as e:
            logger.error(f"Pitman visual generation failed: {str(e)}")
            return await self._ai_pitman_description(text)
    
    async def _ai_pitman_description(self, text: str) -> str:
        """
        Use AI to generate detailed Pitman stroke description
        """
        try:
            prompt = f"""Generate a detailed Pitman shorthand stroke description for:

Text: "{text}"

Provide the Pitman representation using this format:
- Describe each stroke type (curve, straight line, loop)
- Include vowel indicators (dots, dashes)
- Specify stroke angles and positions
- Use common word shortcuts (orthotones)

Example format:
"Madam Speaker" = m-curve(↙) + a-dot(·) + d-line(\\) + a-dot(·) + m-curve(↙) | s-circle(○) + p-upstroke(↗) + e-dot(·) + k-upstroke(↗) + r-hook(⌢)

Provide concise stroke notation for: "{text[:100]}"

Your response (strokes only, no explanation):"""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are a Pitman shorthand expert. Describe strokes precisely."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"AI Pitman description failed: {str(e)}")
            return self._basic_pitman_description(text)
    
    def _basic_pitman_description(self, text: str) -> str:
        """
        Basic Pitman stroke description based on phonetics
        """
        text = text.lower()
        
        # Word-level mappings for common phrases
        word_mappings = {
            "madam": "m↙·d\\·m↙",
            "speaker": "○p↗·k↗r⌢",
            "i": "i↗",
            "rise": "r⌢·i·s○",
            "to": "t─",
            "address": "d\\·r⌢·s○",
            "this": "th⊃·i·s○",
            "matter": "m↙·a·t─·r⌢",
            "the": "─·",
            "and": "⌢",
            "of": "○/",
            "in": "·n",
            "is": "/",
        }
        
        words = text.split()
        result = []
        
        for word in words:
            cleaned = re.sub(r'[^a-z]', '', word)
            if cleaned in word_mappings:
                result.append(word_mappings[cleaned])
            else:
                # Generic phonetic
                result.append(f"{cleaned}[strokes]")
        
        return " ".join(result)
    
    def convert_to_gregg(self, text: str) -> str:
        """
        Convert text to Gregg shorthand (PHONETIC representation)
        """
        try:
            text = text.lower().strip()
            
            # Gregg phonetic rules
            replacements = {
                r'\bmadam\b': 'mdm',
                r'\bspeaker\b': 'spkr',
                r'\brise\b': 'rs',
                r'\baddress\b': 'adrs',
                r'\bmatter\b': 'mtr',
                r'\bthe\b': 'th',
                r'\band\b': 'n',
                r'\bof\b': 'v',
                r'\bto\b': 't',
                r'\bfor\b': 'f',
                r'\bin\b': 'n',
                r'\bis\b': 's',
                r'\byou\b': 'u',
                r'\bhave\b': 'hv',
                r'\bthat\b': 'tha',
                r'\bwith\b': 'w',
                r'\bit\b': 't',
                r'\bat\b': 'a',
                r'\bfrom\b': 'fr',
                r'\bthis\b': 'ths',
                r'tion\b': 'shn',
                r'sion\b': 'shn',
                r'ing\b': 'ng',
                r'ed\b': 'd',
                r'er\b': 'r',
                r'ly\b': 'l',
                r'ful\b': 'fl',
                r'ment\b': 'mnt',
            }
            
            # Apply replacements
            for pattern, replacement in replacements.items():
                text = re.sub(pattern, replacement, text)
            
            # Remove double consonants
            text = re.sub(r'([^aeiou])\1', r'\1', text)
            
            # Simplify common patterns
            text = re.sub(r'ck', 'k', text)
            text = re.sub(r'ph', 'f', text)
            text = re.sub(r'gh', '', text)
            
            # Simplify vowel clusters
            text = re.sub(r'[aeiou]{2,}', lambda m: m.group()[0], text)
            
            return text
            
        except Exception as e:
            logger.error(f"Gregg conversion failed: {str(e)}")
            return text
    
    async def generate_shorthand(self, text: str):
        """Generate Pitman visual + Gregg phonetic"""
        pitman = await self.convert_to_pitman_visual(text)
        gregg = self.convert_to_gregg(text)
        
        return {
            "pitman": pitman,
            "gregg": gregg
        }
