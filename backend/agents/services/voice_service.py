"""
Voice Service for Speech-to-Text and Text-to-Speech using OpenAI
"""
import os
import tempfile
import logging
from typing import Dict, Any, Optional
from pathlib import Path

from openai import OpenAI
from django.conf import settings
from django.core.files.base import ContentFile

logger = logging.getLogger(__name__)


class VoiceService:
    """
    Service for handling voice operations using OpenAI's Whisper (STT) and TTS APIs
    """
    
    # Available TTS voices
    AVAILABLE_VOICES = {
        'alloy': 'Alloy (Neutral)',
        'echo': 'Echo (Male)',
        'fable': 'Fable (British Male)',
        'onyx': 'Onyx (Deep Male)',
        'nova': 'Nova (Female)',
        'shimmer': 'Shimmer (Soft Female)'
    }
    
    DEFAULT_VOICE = 'alloy'
    
    def __init__(self):
        """Initialize the voice service with OpenAI configuration"""
        self.api_key = settings.OPENAI_API_KEY
        
        if not self.api_key:
            raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY in settings.")
        
        self.client = OpenAI(api_key=self.api_key)
        logger.info("VoiceService initialized with OpenAI API")
    
    def speech_to_text(self, audio_data: bytes, language: Optional[str] = None) -> Dict[str, Any]:
        """
        Convert speech to text using OpenAI Whisper
        
        Args:
            audio_data: Audio file bytes
            language: Optional language code (e.g., 'en', 'ar'). If None, Whisper will auto-detect
            
        Returns:
            Dict with transcription result and metadata
        """
        try:
            # Validate audio data
            if not audio_data or len(audio_data) < 100:
                return {
                    'success': False,
                    'error': 'Audio data is too small or empty. Please record at least 1-2 seconds of speech.',
                    'text': ''
                }
            
            logger.info(f"Processing audio with OpenAI Whisper: {len(audio_data)} bytes")
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_file.flush()
                
                try:
                    # Open the file for OpenAI API
                    with open(temp_file.name, 'rb') as audio_file:
                        # Prepare parameters
                        transcript_params = {
                            'file': audio_file,
                            'model': 'whisper-1'
                        }
                        
                        # Add language if specified
                        if language and language.lower() not in ['auto', 'none', '']:
                            transcript_params['language'] = language.lower()
                            logger.info(f"Using specified language: {language}")
                        else:
                            logger.info("Using Whisper automatic language detection")
                        
                        # Call OpenAI Whisper API
                        logger.info("Calling OpenAI Whisper API...")
                        transcript = self.client.audio.transcriptions.create(**transcript_params)
                        
                        # Extract text from response
                        transcript_text = transcript.text.strip() if hasattr(transcript, 'text') else str(transcript).strip()
                        
                        # Get detected language if available
                        detected_language = getattr(transcript, 'language', 'auto-detected')
                        
                        # Validate result
                        if not transcript_text:
                            return {
                                'success': False,
                                'error': 'No speech detected in the audio. Please speak more clearly.',
                                'text': ''
                            }
                        
                        result = {
                            'success': True,
                            'text': transcript_text,
                            'language': detected_language,
                            'audio_size': len(audio_data)
                        }
                        
                        logger.info(f"Whisper transcription successful: '{transcript_text}' (Language: {detected_language})")
                        return result
                        
                finally:
                    # Clean up temp file
                    try:
                        os.unlink(temp_file.name)
                    except:
                        pass
                    
        except Exception as e:
            error_msg = str(e)
            logger.error(f"OpenAI Whisper error: {error_msg}")
            
            # Provide helpful error messages
            if "API key" in error_msg or "authentication" in error_msg.lower():
                error_msg = "OpenAI API authentication error. Please check your API key."
            elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
                error_msg = "OpenAI API quota exceeded. Please try again later."
            
            return {
                'success': False,
                'error': error_msg,
                'text': ''
            }
    
    def text_to_speech(self, text: str, voice: str = DEFAULT_VOICE, speed: float = 1.0) -> Dict[str, Any]:
        """
        Convert text to speech using OpenAI TTS
        
        Args:
            text: Text to convert to speech
            voice: Voice to use (one of AVAILABLE_VOICES keys)
            speed: Speech speed (0.25 to 4.0)
            
        Returns:
            Dict with audio data and metadata
        """
        try:
            # Validate voice
            if voice not in self.AVAILABLE_VOICES:
                voice = self.DEFAULT_VOICE
                logger.warning(f"Invalid voice specified, using default: {voice}")
            
            # Validate speed
            speed = max(0.25, min(4.0, speed))
            
            logger.info(f"Generating speech for {len(text)} characters with voice '{voice}'")
            
            # Call OpenAI TTS API
            response = self.client.audio.speech.create(
                model='tts-1',
                voice=voice,
                input=text,
                speed=speed,
                response_format='mp3'
            )
            
            # Get audio data
            audio_data = response.content
            
            result = {
                'success': True,
                'audio_data': audio_data,
                'voice': voice,
                'speed': speed,
                'text_length': len(text),
                'audio_size': len(audio_data)
            }
            
            logger.info(f"Text-to-speech successful: {len(text)} characters -> {len(audio_data)} bytes")
            return result
            
        except Exception as e:
            logger.error(f"Text-to-speech error: {e}")
            return {
                'success': False,
                'error': str(e),
                'audio_data': None
            }
    
    def save_audio_to_file(self, audio_data: bytes, filename: str) -> ContentFile:
        """
        Save audio data to a Django ContentFile
        
        Args:
            audio_data: Audio bytes
            filename: Filename for the audio file
            
        Returns:
            ContentFile object
        """
        return ContentFile(audio_data, name=filename)


# Singleton instance
_voice_service_instance = None


def get_voice_service() -> VoiceService:
    """Get or create voice service singleton instance"""
    global _voice_service_instance
    if _voice_service_instance is None:
        _voice_service_instance = VoiceService()
    return _voice_service_instance

