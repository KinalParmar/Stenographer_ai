import os
import logging
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import json
import uuid

load_dotenv()
logger = logging.getLogger(__name__)

class ClassifierEngine:
    """Classify conversation domain and speaker roles using GPT"""
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not found in environment")
        self.chat = LlmChat(
            api_key=api_key,
            session_id=str(uuid.uuid4()),
            system_message="You are an expert legal and parliamentary document classifier."
        ).with_model("openai", "gpt-5.2")
        logger.info("Classifier Engine initialized with GPT-5.2")
    
    async def classify_domain(self, transcript_text: str):
        """
        Detect the domain/context of the conversation
        (Courtroom, Parliamentary, Business Meeting, General Discussion, etc.)
        """
        try:
            prompt = f"""Analyze this conversation transcript and classify its domain/context.

Transcript:
{transcript_text[:2000]}...

Return ONLY one of these domains:
- Courtroom Discussion
- Parliamentary Debate
- Legal Consultation
- Business Meeting
- Academic Discussion
- General Conversation

Domain:"""
            
            user_message = UserMessage(text=prompt)
            response = await self.chat.send_message(user_message)
            
            domain = response.strip()
            logger.info(f"Detected domain: {domain}")
            return domain
            
        except Exception as e:
            logger.error(f"Domain classification failed: {str(e)}")
            return "General Conversation"
    
    async def classify_speaker_roles(self, speaker_segments, domain: str):
        """
        Classify the role of each speaker based on their dialogue and context
        """
        try:
            # Create context for role classification
            speakers_text = {}
            for segment in speaker_segments:
                speaker_id = segment['speaker_id']
                if speaker_id not in speakers_text:
                    speakers_text[speaker_id] = []
                speakers_text[speaker_id].append(segment['text'])
            
            # Build prompt for each speaker
            roles = {}
            
            for speaker_id, texts in speakers_text.items():
                combined_text = " ".join(texts[:3])  # First 3 segments
                
                prompt = f"""Context: This is a {domain}.

Speaker's dialogue:
{combined_text[:500]}

Based on the speaking style and content, classify this speaker's role. Choose ONLY from:

For Courtroom: Judge, Lawyer, Prosecutor, Defense Attorney, Witness, Court Reporter, Clerk
For Parliamentary: Member of Parliament, Speaker, Minister, Opposition Leader, Secretary
For General: Participant, Moderator, Interviewer, Interviewee, Expert, Host

Role:"""
                
                try:
                    # Create new chat instance for each classification
                    role_chat = LlmChat(
                        api_key=os.getenv("EMERGENT_LLM_KEY"),
                        session_id=str(uuid.uuid4()),
                        system_message="You are a role classifier."
                    ).with_model("openai", "gpt-5.2")
                    
                    user_message = UserMessage(text=prompt)
                    response = await role_chat.send_message(user_message)
                    role = response.strip()
                    roles[speaker_id] = role
                except:
                    roles[speaker_id] = "Participant"
            
            logger.info(f"Classified {len(roles)} speaker roles")
            return roles
            
        except Exception as e:
            logger.error(f"Role classification failed: {str(e)}")
            # Return default roles
            return {segment['speaker_id']: "Participant" for segment in speaker_segments}
