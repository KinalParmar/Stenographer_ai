import os
import logging
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import uuid

load_dotenv()
logger = logging.getLogger(__name__)

class WorkingClassifier:
    """Classifier that actually works - uses Emergent LLM key"""
    
    def __init__(self):
        api_key = os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not found in environment")
        self.api_key = api_key
        self.engine_type = "openai-gpt"
        logger.info("✅ Classifier initialized with GPT (Emergent key)")
    
    async def classify_domain(self, transcript_text: str):
        """Detect domain using GPT"""
        try:
            prompt = f"""Analyze this conversation and classify its domain.

Transcript:
{transcript_text[:2000]}

Return ONLY one of:
- Courtroom Discussion
- Parliamentary Debate
- Legal Consultation
- Business Meeting
- General Conversation

Domain:"""
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message="You are a domain classifier."
            ).with_model("openai", "gpt-5.2")
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            domain = response.strip()
            logger.info(f"Domain: {domain}")
            return domain
            
        except Exception as e:
            logger.error(f"Domain classification failed: {str(e)}")
            return "General Conversation"
    
    async def classify_speaker_roles(self, speaker_segments, domain: str):
        """Classify speaker roles using GPT"""
        try:
            speakers_text = {}
            for segment in speaker_segments:
                speaker_id = segment['speaker_id']
                if speaker_id not in speakers_text:
                    speakers_text[speaker_id] = []
                speakers_text[speaker_id].append(segment['text'])
            
            roles = {}
            for speaker_id, texts in speakers_text.items():
                combined_text = " ".join(texts[:3])[:500]
                
                prompt = f"""Context: {domain}

Speaker's dialogue:
{combined_text}

Classify this speaker's role. Choose from:
Courtroom: Judge, Lawyer, Prosecutor, Witness
Parliamentary: Member of Parliament, Speaker, Minister
General: Participant, Moderator

Role:"""
                
                try:
                    chat = LlmChat(
                        api_key=self.api_key,
                        session_id=str(uuid.uuid4()),
                        system_message="You are a role classifier."
                    ).with_model("openai", "gpt-5.2")
                    
                    user_message = UserMessage(text=prompt)
                    response = await chat.send_message(user_message)
                    roles[speaker_id] = response.strip()
                except:
                    roles[speaker_id] = "Participant"
            
            logger.info(f"Classified {len(roles)} roles")
            return roles
            
        except Exception as e:
            logger.error(f"Role classification failed: {str(e)}")
            return {seg['speaker_id']: "Participant" for seg in speaker_segments}
