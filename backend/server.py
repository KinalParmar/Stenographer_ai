from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
import aiofiles
import uuid
from datetime import datetime, timezone

from models import TranscriptionResult, TranscriptSegment, ShorthandOutput
from working_asr_engine import WorkingASREngine
from diarization_engine import DiarizationEngine
from working_classifier import WorkingClassifier
from working_shorthand_engine import WorkingShorthandEngine
from speaker_identifier import SpeakerIdentifier

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create temp directory for audio files
TEMP_AUDIO_DIR = ROOT_DIR / "temp_audio"
TEMP_AUDIO_DIR.mkdir(exist_ok=True)

# Initialize working engines (uses Emergent LLM key)
asr_engine = WorkingASREngine()
diarization_engine = DiarizationEngine()
classifier_engine = WorkingClassifier()
shorthand_engine = WorkingShorthandEngine()
speaker_identifier = SpeakerIdentifier()

# Create the main app
app = FastAPI(title="LexiScript Stenography API")

# Create API router
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@api_router.get("/")
async def root():
    return {"message": "LexiScript API - AI Stenography System", "version": "2.0.0", "engine": asr_engine.engine_type}

@api_router.get("/health")
async def health_check():
    engine_status = {
        "asr": asr_engine.engine_type,
        "classifier": classifier_engine.engine_type,
        "shorthand": shorthand_engine.engine_type
    }
    return {"status": "healthy", "engines": engine_status}

@api_router.post("/transcribe", response_model=TranscriptionResult)
async def transcribe_audio(audio: UploadFile = File(...)):
    """
    Main endpoint to process audio and generate stenography transcript
    
    Steps:
    1. Save uploaded audio
    2. Transcribe using Whisper (Groq FREE or OpenAI)
    3. Detect speakers (voice-based)
    4. Classify domain and roles
    5. Extract names (if available)
    6. Generate speaker labels (Name > Role > Person X)
    7. Generate shorthand
    8. Format as script
    9. Save to database
    10. Return structured result
    """
    try:
        logger.info(f"Received audio file: {audio.filename}")
        
        # Validate file type
        allowed_extensions = ['.wav', '.mp3', '.m4a', '.mp4', '.mpeg', '.mpga', '.webm']
        file_ext = Path(audio.filename).suffix.lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Save uploaded file
        file_id = str(uuid.uuid4())
        audio_path = TEMP_AUDIO_DIR / f"{file_id}{file_ext}"
        
        async with aiofiles.open(audio_path, 'wb') as out_file:
            content = await audio.read()
            await out_file.write(content)
        
        logger.info(f"Audio saved to: {audio_path}")
        
        # Step 1: Transcribe audio
        logger.info("Starting transcription...")
        try:
            transcription = await asr_engine.transcribe_audio(str(audio_path))
        except Exception as e:
            error_msg = str(e)
            if "budget" in error_msg.lower() or "exceeded" in error_msg.lower():
                raise HTTPException(
                    status_code=402,
                    detail="API budget exceeded. Please add balance to your Emergent LLM key OR get a FREE Groq API key at https://console.groq.com"
                )
            elif "invalid" in error_msg.lower() and "key" in error_msg.lower():
                raise HTTPException(
                    status_code=401,
                    detail="Invalid API key. Please get a FREE Groq API key at https://console.groq.com and add to .env as GROQ_API_KEY=gsk_..."
                )
            else:
                raise HTTPException(
                    status_code=500,
                    detail=f"Transcription failed: {error_msg}"
                )
        
        full_text = transcription['text']
        language = transcription['language']
        segments = transcription['segments']
        
        # Calculate audio duration
        audio_duration = segments[-1]['end'] if segments else 0
        
        # Step 2: Detect speakers (voice-based diarization)
        logger.info("Detecting speakers based on voice...")
        speaker_segments = diarization_engine.detect_speakers(segments)
        
        # Step 3: Classify domain
        logger.info("Classifying domain...")
        domain = await classifier_engine.classify_domain(full_text)
        
        # Step 4: Classify speaker roles
        logger.info("Classifying speaker roles...")
        speaker_roles = await classifier_engine.classify_speaker_roles(speaker_segments, domain)
        
        # Step 5: Generate speaker labels (Name > Role > Person X)
        logger.info("Generating speaker labels for script format...")
        speaker_labels = await speaker_identifier.assign_names_to_speakers(
            speaker_segments, speaker_roles, domain
        )
        
        # Determine format style
        format_style = "script" if "Courtroom" in domain or "Parliamentary" in domain else "standard"
        
        # Step 6: Generate shorthand for each segment
        logger.info("Generating shorthand...")
        transcript_segments = []
        
        for segment in speaker_segments:
            shorthand = await shorthand_engine.generate_shorthand(segment['text'])
            
            # Get speaker display label
            speaker_label = speaker_labels.get(
                segment['speaker_id'], 
                f"Speaker {segment['speaker_id'].split('_')[-1]}"
            )
            
            transcript_seg = TranscriptSegment(
                speaker_id=segment['speaker_id'],
                speaker_label=speaker_label,  # Name, Role, or Person X
                role=speaker_roles.get(segment['speaker_id'], "Unknown"),
                text=segment['text'],
                start_time=segment['start_time'],
                end_time=segment['end_time'],
                shorthand=ShorthandOutput(**shorthand)
            )
            transcript_segments.append(transcript_seg)
        
        # Step 7: Create result object
        result = TranscriptionResult(
            id=file_id,
            detected_domain=domain,
            detected_language=language,
            transcript=transcript_segments,
            audio_duration=audio_duration,
            format_style=format_style,
            created_at=datetime.now(timezone.utc)
        )
        
        # Step 8: Save to MongoDB
        logger.info("Saving to database...")
        doc = result.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.transcriptions.insert_one(doc)
        
        # Cleanup: Remove temporary audio file
        try:
            os.remove(audio_path)
        except:
            pass
        
        logger.info(f"Transcription complete. ID: {file_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transcription failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@api_router.get("/transcriptions")
async def get_transcriptions(limit: int = 10):
    """
    Get recent transcriptions from database
    """
    try:
        transcriptions = await db.transcriptions.find(
            {}, 
            {"_id": 0}
        ).sort("created_at", -1).limit(limit).to_list(limit)
        
        return {"transcriptions": transcriptions, "count": len(transcriptions)}
    except Exception as e:
        logger.error(f"Failed to fetch transcriptions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch transcriptions")

@api_router.get("/transcriptions/{transcription_id}")
async def get_transcription(transcription_id: str):
    """
    Get specific transcription by ID
    """
    try:
        transcription = await db.transcriptions.find_one(
            {"id": transcription_id},
            {"_id": 0}
        )
        
        if not transcription:
            raise HTTPException(status_code=404, detail="Transcription not found")
        
        return transcription
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch transcription: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch transcription")

# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
