import re
import logging
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import uuid

load_dotenv()
logger = logging.getLogger(__name__)

class ShorthandEngineV2:
    """Convert text to Pitman symbols and Gregg phonetic shorthand"""
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        self.api_key = api_key
        logger.info("Enhanced Shorthand Engine initialized")
    
    async def convert_to_pitman(self, text: str) -> str:
        """
        Convert text to Pitman shorthand SYMBOLS using AI
        Returns Unicode-based symbol representation
        """
        try:
            prompt = f"""Convert this English text to Pitman shorthand notation:

Text: "{text}"

Pitman shorthand uses:
1. Consonant strokes: straight lines and curves for consonants
2. Vowel dots/dashes: placed above, on, or below the line
3. Special symbols for common words

Provide a Unicode-approximated Pitman representation using:
- Strokes: │ ─ / \\ ┐ └ ┘ ┌ ╱ ╲
- Curves: ⌒ ⌣ ∼ ○ ◡ ⌢ ∪
- Dots: · ∙ • (for vowels)
- Dashes: - – (for long vowels)

Common word shortcuts:
- "the" = "─·" 
- "of" = "○╱"
- "and" = "⌢"
- "to" = "┐"

Provide the shorthand for: "{text[:100]}"

Response format: [shorthand symbols]  (brief explanation)
Example: ─·∼· (the-s) for "thesis"

Your response:"""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are a certified Pitman shorthand expert."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            logger.info(f"Pitman conversion: {response[:100]}")
            return response.strip()
            
        except Exception as e:
            logger.error(f"Pitman AI conversion failed: {str(e)}")
            return self._fallback_pitman(text)
    
    def _fallback_pitman(self, text: str) -> str:
        """Fallback Pitman using basic Unicode symbols"""
        # Simple phonetic mapping
        text = text.lower()
        # Common word replacements
        replacements = {
            ' the ': ' ─· ',
            ' and ': ' ⌢ ',
            ' of ': ' ○╱ ',
            ' to ': ' ┐ ',
            ' in ': ' ∙ ',
            ' is ': ' ╱ ',
            ' for ': ' ╱○ ',
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        # Convert remaining text
        result = []
        for char in text:
            if char.isalpha():
                # Basic consonant approximations
                if char in 'pbtd': result.append('│')
                elif char in 'kg': result.append('┌')
                elif char in 'fv': result.append('╱')
                elif char in 'sz': result.append('∼')
                elif char in 'mn': result.append('⌢')
                elif char in 'lr': result.append('─')
                elif char in 'aeiou': result.append('·')
                else: result.append(char)
            else:
                result.append(char)
        
        return ''.join(result)
    
    def convert_to_gregg(self, text: str) -> str:
        """
        Convert text to Gregg shorthand (PHONETIC representation)
        Gregg is more phonetic than Pitman
        """
        try:
            text = text.lower().strip()
            
            # Gregg phonetic rules
            replacements = {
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
            
            # Remove silent letters and double consonants
            text = re.sub(r'([^aeiou])\1', r'\1', text)  # Remove double consonants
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
        """Generate both Pitman symbols and Gregg phonetic"""
        pitman = await self.convert_to_pitman(text)
        gregg = self.convert_to_gregg(text)
        
        return {
            "pitman": pitman,
            "gregg": gregg
        }
