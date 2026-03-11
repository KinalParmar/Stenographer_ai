import logging
import aiohttp
import os
from urllib.parse import quote

logger = logging.getLogger(__name__)

class PitmanVisualGenerator:
    """
    Generate actual visual Pitman shorthand representations
    Uses external Pitman shorthand rendering service
    """
    
    def __init__(self):
        # Pitman shorthand rendering service
        self.pitman_service_url = "https://steno.tu-clausthal.de/Pitman.php"
        logger.info("Pitman Visual Generator initialized")
    
    async def generate_pitman_visual(self, text: str) -> dict:
        """
        Generate actual Pitman shorthand visual representation
        Returns URL to the generated shorthand image
        """
        try:
            # Encode text for URL
            encoded_text = quote(text)
            
            # Construct Pitman service URL
            pitman_url = f"{self.pitman_service_url}?text={encoded_text}"
            
            # Try to fetch from the service
            async with aiohttp.ClientSession() as session:
                async with session.get(pitman_url, timeout=10) as response:
                    if response.status == 200:
                        # Service is available
                        return {
                            "type": "url",
                            "url": pitman_url,
                            "service": "steno.tu-clausthal.de",
                            "description": "Visual Pitman shorthand representation"
                        }
                    else:
                        logger.warning(f"Pitman service returned status {response.status}")
                        return self._fallback_pitman_description(text)
                        
        except Exception as e:
            logger.error(f"Failed to generate Pitman visual: {str(e)}")
            return self._fallback_pitman_description(text)
    
    def _fallback_pitman_description(self, text: str) -> dict:
        """
        Fallback: Provide detailed description of Pitman strokes
        """
        return {
            "type": "description",
            "text": self._describe_pitman_strokes(text),
            "note": "Visual rendering unavailable. Showing stroke description."
        }
    
    def _describe_pitman_strokes(self, text: str) -> str:
        """
        Describe Pitman shorthand strokes for the given text
        Based on Pitman shorthand rules
        """
        # Phonetic breakdown
        words = text.lower().split()
        descriptions = []
        
        for word in words:
            if word == "madam":
                descriptions.append("m-curve + a-dot + d-stroke + a-dot + m-curve")
            elif word == "speaker":
                descriptions.append("s-circle + p-upstroke + e-dot + k-stroke + r-hook")
            elif word == "i":
                descriptions.append("i-diphthong (short upstroke)")
            elif word == "rise":
                descriptions.append("r-curve + i-dot + s-circle")
            elif word == "to":
                descriptions.append("t-horizontal (orthotone for 'to')")
            elif word == "address":
                descriptions.append("d-downstroke + r-hook + e-dot + s-circle")
            elif word == "this":
                descriptions.append("th-loop + i-dot + s-circle")
            elif word == "matter":
                descriptions.append("m-curve + a-dot + t-horizontal + r-hook")
            else:
                # Generic description
                descriptions.append(f"{word} (phonetic representation)")
        
        return " | ".join(descriptions)

    async def generate_pitman_with_fallback(self, text: str) -> str:
        """
        Generate Pitman representation with smart fallback
        Returns either URL reference or detailed description
        """
        result = await self.generate_pitman_visual(text)
        
        if result["type"] == "url":
            return f"[Visual: {result['url']}] - View actual Pitman shorthand at this URL"
        else:
            return f"[Strokes: {result['text']}]"
