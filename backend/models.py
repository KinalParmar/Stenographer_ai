from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime
import uuid

class ShorthandOutput(BaseModel):
    pitman: str
    gregg: str

class TranscriptSegment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    speaker_id: str
    speaker_label: str  # This will be the display name (name, role, or Person 1/2/3)
    role: Optional[str] = "Unknown"  # Actual role classification
    text: str
    start_time: float
    end_time: float
    shorthand: Optional[ShorthandOutput] = None

class TranscriptionResult(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    detected_domain: str
    detected_language: str
    transcript: List[TranscriptSegment]
    audio_duration: float
    format_style: str = "standard"  # 'standard' or 'script'
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TranscriptionCreate(BaseModel):
    audio_filename: str
