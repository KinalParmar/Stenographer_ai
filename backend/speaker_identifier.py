import os
import logging
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import uuid

load_dotenv()
logger = logging.getLogger(__name__)

class SpeakerIdentifier:
    """Extract actual speaker names from conversation content"""
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not found in environment")
        self.api_key = api_key
        logger.info("Speaker Identifier initialized")
    
    async def extract_speaker_names(self, speaker_segments, domain: str):
        """
        Extract actual speaker names from dialogue content
        For Parliamentary: Extract MP names, minister names, etc.
        For Courtroom: Extract judge name, lawyer names, witness names
        """
        try:
            # Collect all dialogue for name extraction
            all_text = " ".join([seg['text'] for seg in speaker_segments[:10]])  # First 10 segments
            
            prompt = f"""Context: This is a {domain}.

Transcript excerpt:
{all_text[:2000]}

Task: Extract ACTUAL NAMES of speakers mentioned in this conversation.

For Parliamentary Debates, look for:
- Member names (e.g., "Rahul Gandhi", "Narendra Modi")
- Ministers being addressed
- Speaker references

For Courtroom Discussions, look for:
- Judge names
- Lawyer names  
- Witness names
- References to "Your Honor", "Counsel", etc.

Return ONLY a JSON object mapping speaker identifiers to names:
{{
  "names_found": ["Name1", "Name2", ...],
  "context": "brief context about who they are"
}}

If no specific names are mentioned, return: {{"names_found": [], "context": "No names mentioned"}}"""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are an expert at extracting names from legal and parliamentary transcripts."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            logger.info(f"Name extraction response: {response}")
            
            # Try to parse JSON
            import json
            try:
                result = json.loads(response.strip())
                return result.get('names_found', [])
            except:
                # If not JSON, just return empty
                return []
                
        except Exception as e:
            logger.error(f"Name extraction failed: {str(e)}")
            return []
    
    async def assign_names_to_speakers(self, speaker_segments, roles, domain: str):
        """
        Match extracted names to speaker IDs based on role and context
        """
        try:
            # Extract names from dialogue
            names = await self.extract_speaker_names(speaker_segments, domain)
            
            if not names:
                # No names found, return roles only
                return roles
            
            # Create mapping of speaker_id to name
            speaker_names = {}
            
            # Use GPT to intelligently match names to speakers
            speakers_info = []
            for seg in speaker_segments[:5]:  # First 5 speakers
                speaker_id = seg['speaker_id']
                if speaker_id not in speakers_info:
                    speakers_info.append({
                        'id': speaker_id,
                        'role': roles.get(speaker_id, 'Unknown'),
                        'sample_text': seg['text'][:200]
                    })
            
            speakers_list = "\n".join([f"- {s['id']} ({s['role']}): {s['sample_text']}" for s in speakers_info[:3]])
            
            prompt = f"""Context: {domain}

Extracted names: {', '.join(names)}

Speakers and their dialogue samples:
{speakers_list}

Task: Match each speaker ID to their most likely name from the extracted names list.
Consider:
1. Role match (e.g., if role is "Judge", match to judge's name)
2. Context from dialogue
3. Parliamentary protocol (e.g., Speaker addresses members by name)

Return ONLY a JSON object:
{{
  "Speaker_0": "Name or Role",
  "Speaker_1": "Name or Role"
}}

Use the role as fallback if name can't be determined."""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are a name-matching expert."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            import json
            try:
                speaker_names = json.loads(response.strip())
                logger.info(f"Matched speaker names: {speaker_names}")
                return speaker_names
            except:
                logger.warning("Failed to parse speaker name matching, using roles")
                return roles
                
        except Exception as e:
            logger.error(f"Name assignment failed: {str(e)}")
            return roles
