import re
import logging

logger = logging.getLogger(__name__)

class ShorthandEngine:
    """Convert text to Pitman and Gregg shorthand representations"""
    
    def __init__(self):
        # Pitman shorthand rules (phonetic-based)
        self.pitman_rules = {
            # Vowel removal and consonant simplification
            r'\bthe\b': 'th',
            r'\band\b': 'n',
            r'\bfor\b': 'f',
            r'\bwith\b': 'w',
            r'\bthat\b': 'tht',
            r'ing\b': 'ng',
            r'tion\b': 'shn',
            r'ould\b': 'd',
            r'ight\b': 't',
            # Remove most vowels but keep first
            r'([bcdfghjklmnpqrstvwxyz])a([bcdfghjklmnpqrstvwxyz])': r'\1\2',
            r'([bcdfghjklmnpqrstvwxyz])e([bcdfghjklmnpqrstvwxyz])': r'\1\2',
            r'([bcdfghjklmnpqrstvwxyz])i([bcdfghjklmnpqrstvwxyz])': r'\1\2',
            r'([bcdfghjklmnpqrstvwxyz])o([bcdfghjklmnpqrstvwxyz])': r'\1\2',
            r'([bcdfghjklmnpqrstvwxyz])u([bcdfghjklmnpqrstvwxyz])': r'\1\2',
        }
        
        # Gregg shorthand rules (more phonetic)
        self.gregg_rules = {
            r'\bthe\b': 'th',
            r'\band\b': 'n',
            r'\bfor\b': 'f',
            r'\bof\b': 'v',
            r'\bto\b': 't',
            r'\bin\b': 'n',
            r'\bis\b': 's',
            r'tion\b': 'sh',
            r'ing\b': 'ng',
            r'ed\b': 'd',
            r'er\b': 'r',
            r'ould\b': 'd',
        }
        
        logger.info("Shorthand Engine initialized")
    
    def convert_to_pitman(self, text: str) -> str:
        """Convert text to Pitman shorthand phonetic representation"""
        try:
            text = text.lower().strip()
            
            # Apply Pitman rules
            for pattern, replacement in self.pitman_rules.items():
                text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
            
            # Remove most vowels (keeping initial vowels)
            words = text.split()
            pitman_words = []
            
            for word in words:
                if len(word) > 2:
                    # Keep first letter, remove internal vowels, keep consonants
                    first_char = word[0]
                    rest = re.sub(r'[aeiou]', '', word[1:])
                    pitman_word = first_char + rest
                    pitman_words.append(pitman_word)
                else:
                    pitman_words.append(word)
            
            return ' '.join(pitman_words)
            
        except Exception as e:
            logger.error(f"Pitman conversion failed: {str(e)}")
            return text
    
    def convert_to_gregg(self, text: str) -> str:
        """Convert text to Gregg shorthand phonetic representation"""
        try:
            text = text.lower().strip()
            
            # Apply Gregg rules
            for pattern, replacement in self.gregg_rules.items():
                text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
            
            # Simplified vowel removal (less aggressive than Pitman)
            words = text.split()
            gregg_words = []
            
            for word in words:
                if len(word) > 3:
                    # Remove vowels from middle, keep first and last
                    first_char = word[0]
                    last_char = word[-1]
                    middle = re.sub(r'[aeiou]', '', word[1:-1])
                    gregg_word = first_char + middle + last_char
                    gregg_words.append(gregg_word)
                else:
                    gregg_words.append(word)
            
            return ' '.join(gregg_words)
            
        except Exception as e:
            logger.error(f"Gregg conversion failed: {str(e)}")
            return text
    
    def generate_shorthand(self, text: str):
        """Generate both Pitman and Gregg shorthand"""
        return {
            "pitman": self.convert_to_pitman(text),
            "gregg": self.convert_to_gregg(text)
        }
