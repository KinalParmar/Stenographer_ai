import re
import logging
import os
from pitman_technical_generator import PitmanTechnicalGenerator
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class ShorthandEngineV4:
    """Generate detailed technical Pitman and Gregg phonetic shorthand"""
    
    def __init__(self):
        self.pitman_generator = PitmanTechnicalGenerator()
        logger.info("Shorthand Engine V4 initialized")
    
    async def convert_to_pitman_technical(self, text: str) -> str:
        """
        Generate detailed technical Pitman breakdown
        Format: ch-stroke(heavy \, 60° down-right) + o-dash(-, 2nd-place after ch)...
        """
        try:
            breakdown = await self.pitman_generator.generate_technical_breakdown(text)
            return breakdown
        except Exception as e:
            logger.error(f"Pitman technical conversion failed: {str(e)}")
            return f'Technical breakdown unavailable for: "{text[:50]}"'
    
    def convert_to_gregg(self, text: str) -> str:
        """
        Convert text to Gregg shorthand (PHONETIC representation)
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
                r'\bfrom\b': 'fr',
                r'\bthis\b': 'ths',
                r'\byour\b': 'ur',
                r'\bhonor\b': 'hnr',
                r'\bcourt\b': 'crt',
                r'\bjudge\b': 'jdg',
                r'\blawyer\b': 'lwr',
                r'\bwitness\b': 'wtns',
                r'\bobject\b': 'obj',
                r'\boverruled\b': 'ovrrld',
                r'\bsustained\b': 'sstnd',
                r'tion\b': 'shn',
                r'sion\b': 'shn',
                r'ing\b': 'ng',
                r'ed\b': 'd',
                r'er\b': 'r',
            }
            
            for pattern, replacement in replacements.items():
                text = re.sub(pattern, replacement, text)
            
            # Remove double consonants
            text = re.sub(r'([^aeiou])\1', r'\1', text)
            text = re.sub(r'ck', 'k', text)
            text = re.sub(r'ph', 'f', text)
            
            return text
            
        except Exception as e:
            logger.error(f"Gregg conversion failed: {str(e)}")
            return text
    
    async def generate_shorthand(self, text: str):
        """Generate detailed technical Pitman + Gregg phonetic"""
        pitman = await self.convert_to_pitman_technical(text)
        gregg = self.convert_to_gregg(text)
        
        return {
            "pitman": pitman,
            "gregg": gregg
        }
