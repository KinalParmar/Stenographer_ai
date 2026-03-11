import logging
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import uuid

load_dotenv()
logger = logging.getLogger(__name__)

class PitmanTechnicalGenerator:
    """
    Generate detailed technical Pitman shorthand breakdown
    Format: ch-stroke(heavy \, 60° down-right) + o-dash(-, 2nd-place after ch) + r-hook(⌢, final)...
    """
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not found in environment")
        self.api_key = api_key
        logger.info("Pitman Technical Generator initialized")
    
    async def generate_technical_breakdown(self, text: str) -> str:
        """
        Generate detailed technical Pitman breakdown
        Example output format from user's image:
        چوتوزین کے = ch-stroke(heavy \, 60° down-right) + o-dash(-, 2nd-place after ch) + 
        r-hook(⌢, final) + n-stroke(light /, 60° up-right) + i-dot(·, 1st-place before n)
        """
        try:
            prompt = f"""You are a Pitman shorthand expert. Generate DETAILED TECHNICAL breakdown for this text.

Text: "{text}"

Format EXACTLY like this example:
"word" = ch-stroke(heavy \\, 60° down-right) + o-dash(-, 2nd-place after ch) + r-hook(⌢, final) + n-stroke(light /, 60° up-right) + i-dot(·, 1st-place before n) | g-stroke(heavy -, horizontal) + e-dot(·, 3rd-place after g)

RULES:
1. Break down EACH phoneme/sound
2. Specify stroke type: ch-stroke, n-stroke, r-hook, etc.
3. Include weight: (heavy) or (light)
4. Include angle: 60° down-right, 60° up-right, horizontal, etc.
5. Include symbol: \\, /, -, ⌢, ·, etc.
6. For vowels: specify position (1st-place, 2nd-place, 3rd-place)
7. Separate strokes with +
8. Separate words with |

Provide technical breakdown for: "{text[:100]}"

Your breakdown:"""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are a Pitman shorthand technical expert. Provide detailed stroke-by-stroke breakdowns."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            # Clean up response
            breakdown = response.strip()
            
            # Ensure it starts with word = ...
            if '=' not in breakdown:
                breakdown = f'"{text[:30]}..." = {breakdown}'
            
            logger.info(f"Generated Pitman technical breakdown: {breakdown[:100]}...")
            return breakdown
            
        except Exception as e:
            logger.error(f"Pitman technical generation failed: {str(e)}")
            return self._fallback_technical(text)
    
    def _fallback_technical(self, text: str) -> str:
        """
        Fallback technical breakdown if AI fails
        """
        words = text.split()[:3]  # First 3 words
        breakdowns = []
        
        for word in words:
            # Simple phonetic breakdown
            word_lower = word.lower()
            if len(word_lower) > 0:
                breakdown = f'"{word}" = '
                strokes = []
                
                for i, char in enumerate(word_lower):
                    if char in 'bcdfghjklmnpqrstvwxyz':
                        # Consonant
                        angle = '60° down-right' if i % 2 == 0 else '60° up-right'
                        weight = 'heavy' if char in 'bdgvz' else 'light'
                        strokes.append(f"{char}-stroke({weight} /, {angle})")
                    elif char in 'aeiou':
                        # Vowel
                        position = ['1st-place', '2nd-place', '3rd-place'][i % 3]
                        strokes.append(f"{char}-dot(·, {position})")
                
                breakdown += ' + '.join(strokes)
                breakdowns.append(breakdown)
        
        return ' | '.join(breakdowns)
