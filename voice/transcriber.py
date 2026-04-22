import os
import time
from typing import Dict, Any
from werkzeug.datastructures import FileStorage
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_BASE_URL, WHISPER_MODEL, logger

class VoiceTranscriber:
    def __init__(self):
        self.api_key = OPENAI_API_KEY
        self.client = OpenAI(api_key=self.api_key, base_url=OPENAI_BASE_URL) if self.api_key and self.api_key != "your_actual_key_here" else None

    def is_configured(self) -> bool:
        return self.client is not None

    def transcribe(self, audio_file: FileStorage) -> Dict[str, Any]:
        """Transcribes incoming audio file using OpenAI Whisper."""
        if not self.is_configured():
            logger.warning("Mocking WHISPER response - API key missing.")
            return {
                "transcript": "hello this is a mocked transcription since no api key was provided",
                "language": "en",
                "duration_seconds": 2.0
            }
            
        # Secure file validation
        file_ext = os.path.splitext(audio_file.filename)[1].lower()
        if file_ext not in ['.webm', '.wav', '.mp3', '.ogg', '.m4a']:
            return {"error": f"Unsupported audio format: {file_ext}"}
            
        start_time = time.time()
        try:
            transcript_obj = self.client.audio.transcriptions.create(
                model=WHISPER_MODEL, 
                file=(audio_file.filename, audio_file.read()),
                response_format="verbose_json"
            )
            duration = time.time() - start_time
            
            return {
                "transcript": transcript_obj.text,
                "language": transcript_obj.language,
                "duration_seconds": duration
            }
        except Exception as e:
            logger.error(f"Whisper Transcription Error: {e}")
            return {"error": "Transcription failed."}

transcriber = VoiceTranscriber()
