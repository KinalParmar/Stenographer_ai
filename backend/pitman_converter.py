import logging
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import uuid

load_dotenv()
logger = logging.getLogger(__name__)

class PitmanConverter:
    """
    Convert text to Pitman shorthand symbol descriptions
    Since actual Pitman requires special fonts/rendering, we provide detailed symbol descriptions
    """
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        self.api_key = api_key
        
        # Pitman symbol mappings (descriptions of how to draw symbols)
        self.pitman_consonants = {
            'p': '┘ (light downward stroke)',
            'b': '┘ (heavy downward stroke)',
            't': '┴ (light horizontal stroke)', 
            'd': '┴ (heavy horizontal stroke)',
            'k': '┌ (light upward stroke)',
            'g': '┌ (heavy upward stroke)',
            'ch': '⌒ (light shallow curve)',
            'j': '⌒ (heavy shallow curve)',
            'f': '/ (light slant down-right)',
            'v': '/ (heavy slant down-right)',
            'th': '\\ (light slant down-left)',
            's': '∼ (light wavy line)',
            'z': '∼ (heavy wavy line)',
            'sh': '∪ (light semicircle)',
            'zh': '∪ (heavy semicircle)',
            'm': '⌢ (light arc upward)',
            'n': '⌢ (heavy arc upward)',
            'ng': '⌣ (light arc downward)',
            'l': '│ (light vertical)',
            'r': '╱ (light diagonal)',
            'w': '○ (small circle)',
            'y': '◡ (small hook)',
            'h': '· (dot)',
        }
        
        # Vowel indicators (dots and dashes)
        self.pitman_vowels = {
            'a': '· (dot at beginning)',
            'e': '· (dot at middle)',
            'i': '· (dot at end)',
            'o': '- (dash at beginning)',
            'u': '- (dash at middle)',
        }
        
        logger.info("Pitman Converter initialized")
    
    async def convert_to_pitman_symbols(self, text: str) -> str:
        """
        Convert text to Pitman shorthand symbol representation using AI
        Returns Unicode-approximated symbols or descriptions
        """
        try:
            prompt = f"""Convert this text to Pitman shorthand representation:

Text: "{text}"

Provide the Pitman shorthand using these Unicode symbols and descriptions:
- Use strokes: │ ─ / \\ ┘ └ ┐ ┌ 
- Use curves: ⌒ ⌣ ∼ ○ ◡
- Use dots for vowels: · (above/below/through)
- Indicate thickness with (light) or (heavy)

Example:
"the" = "─(light)·" (horizontal stroke with dot above)
"cat" = "┌(light) · ─(light)" (k-a-t sounds)

Provide a phonetic breakdown with symbol descriptions for: "{text[:50]}"

Format each word: [phonetic] → [symbols]"""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are a Pitman shorthand expert. Convert text to shorthand symbols using Unicode approximations."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"Pitman symbol conversion failed: {str(e)}")
            # Fallback to basic phonetic
            return self._basic_pitman_approximation(text)
    
    def _basic_pitman_approximation(self, text: str) -> str:
        """
        Basic Pitman approximation using Unicode characters
        """
        text = text.lower()
        result = []
        
        words = text.split()
        for word in words:
            symbols = []
            for char in word:
                if char in self.pitman_consonants:
                    symbols.append(self.pitman_consonants[char])
                elif char in self.pitman_vowels:
                    symbols.append(self.pitman_vowels[char])
            result.append(''.join(symbols) if symbols else word)
        
        return ' '.join(result)
