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
- References to "Your Honor", "Counselor", etc.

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
    
    def generate_speaker_labels(self, speaker_segments, roles, domain: str, extracted_names: list = None):
        """
        Generate speaker labels for script format
        Priority: Name > Role > Person 1/2/3
        """
        speaker_labels = {}
        speaker_counter = 1
        
        # Get unique speakers
        unique_speakers = []
        for seg in speaker_segments:
            if seg['speaker_id'] not in unique_speakers:
                unique_speakers.append(seg['speaker_id'])
        
        # Assign labels
        for speaker_id in unique_speakers:
            role = roles.get(speaker_id, "Unknown")
            
            # Try to match with extracted names
            if extracted_names and len(extracted_names) >= speaker_counter:
                # Use extracted name
                speaker_labels[speaker_id] = extracted_names[speaker_counter - 1]
            elif role and role != "Unknown" and role != "Participant":
                # Use role
                speaker_labels[speaker_id] = role
            else:
                # Use Person 1, Person 2, etc.
                speaker_labels[speaker_id] = f"Person {speaker_counter}"
            
            speaker_counter += 1
        
        return speaker_labels
    
    async def assign_names_to_speakers(self, speaker_segments, roles, domain: str):
        """
        Match extracted names to speaker IDs based on role and context
        For script format, prioritize: Name > Role > Person X
        """
        try:
            # Extract names from dialogue
            names = await self.extract_speaker_names(speaker_segments, domain)
            
            # Generate labels (will use names, roles, or Person X)
            speaker_labels = self.generate_speaker_labels(
                speaker_segments, roles, domain, names
            )
            
            logger.info(f"Speaker labels: {speaker_labels}")
            return speaker_labels
                
        except Exception as e:
            logger.error(f"Name assignment failed: {str(e)}")
            # Fallback to Person 1, Person 2, etc.
            return self.generate_speaker_labels(speaker_segments, roles, domain, None)
