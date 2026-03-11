import logging
import numpy as np

logger = logging.getLogger(__name__)

class DiarizationEngine:
    """Simple speaker diarization using segment-based heuristics"""
    
    def __init__(self):
        self.silence_threshold = 2.0  # seconds of silence to indicate speaker change
        logger.info("Diarization Engine initialized")
    
    def detect_speakers(self, segments):
        """
        Detect different speakers based on pause patterns and segment timing
        This is a simplified approach - for production, use Pyannote or similar
        """
        try:
            if not segments:
                return []
            
            speaker_segments = []
            current_speaker_id = 0
            last_end_time = 0
            
            for segment in segments:
                start_time = segment.get('start', 0)
                end_time = segment.get('end', 0)
                text = segment.get('text', '').strip()
                
                # Detect speaker change based on pause duration
                pause_duration = start_time - last_end_time
                
                # If significant pause, likely a different speaker
                if pause_duration > self.silence_threshold:
                    current_speaker_id += 1
                
                speaker_segments.append({
                    "speaker_id": f"Speaker_{current_speaker_id}",
                    "text": text,
                    "start_time": start_time,
                    "end_time": end_time
                })
                
                last_end_time = end_time
            
            # Merge consecutive segments from same speaker
            merged_segments = self._merge_consecutive_speakers(speaker_segments)
            
            logger.info(f"Detected {current_speaker_id + 1} speakers in conversation")
            return merged_segments
            
        except Exception as e:
            logger.error(f"Speaker diarization failed: {str(e)}")
            return []
    
    def _merge_consecutive_speakers(self, segments):
        """Merge consecutive segments from the same speaker"""
        if not segments:
            return []
        
        merged = []
        current = segments[0].copy()
        
        for segment in segments[1:]:
            if segment['speaker_id'] == current['speaker_id']:
                # Merge with current
                current['text'] += " " + segment['text']
                current['end_time'] = segment['end_time']
            else:
                # Save current and start new
                merged.append(current)
                current = segment.copy()
        
        merged.append(current)  # Add last segment
        return merged
