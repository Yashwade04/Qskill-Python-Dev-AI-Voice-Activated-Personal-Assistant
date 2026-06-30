"""
Speech Recognition Service

Captures audio from the microphone and converts it to text.
Supports two backends:
    1. Google Web Speech API (default, online, free)
    2. faster-whisper (optional, offline, requires model download)
"""

import logging

logger = logging.getLogger(__name__)

# Lazy imports to avoid errors if audio hardware is unavailable
_recognizer = None
_whisper_model = None


def _get_recognizer():
    """Lazily initialize the SpeechRecognition recognizer."""
    global _recognizer
    if _recognizer is None:
        import speech_recognition as sr
        _recognizer = sr.Recognizer()
        # Adjust for ambient noise sensitivity
        _recognizer.dynamic_energy_threshold = True
        _recognizer.energy_threshold = 300
    return _recognizer


def _get_whisper_model():
    """Lazily initialize the faster-whisper model."""
    global _whisper_model
    if _whisper_model is None:
        from app.config import settings
        try:
            from faster_whisper import WhisperModel
            logger.info("🔄 Loading Whisper model: %s", settings.WHISPER_MODEL)
            _whisper_model = WhisperModel(
                settings.WHISPER_MODEL,
                device="cpu",
                compute_type="int8",
            )
            logger.info("✅ Whisper model loaded successfully")
        except ImportError:
            logger.warning("⚠️ faster-whisper not installed. Falling back to Google Speech API.")
            return None
        except Exception as e:
            logger.error("❌ Failed to load Whisper model: %s", str(e))
            return None
    return _whisper_model


def listen_from_microphone(timeout: int = 5, phrase_time_limit: int = 15) -> dict:
    """
    Capture audio from the microphone and convert it to text.

    Args:
        timeout: Maximum seconds to wait for speech to begin (default: 5).
        phrase_time_limit: Maximum seconds for a single phrase (default: 15).

    Returns:
        Dictionary with:
            - success (bool): Whether transcription was successful
            - text (str): Transcribed text or error message
            - engine (str): Which engine was used ("google" or "whisper")
    """
    import speech_recognition as sr
    from app.config import settings

    recognizer = _get_recognizer()

    try:
        with sr.Microphone() as source:
            logger.info("🎤 Adjusting for ambient noise...")
            recognizer.adjust_for_ambient_noise(source, duration=1)

            logger.info("🎤 Listening... (timeout: %ds, max phrase: %ds)", timeout, phrase_time_limit)
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit,
            )

    except sr.WaitTimeoutError:
        logger.warning("⏰ Listening timed out — no speech detected")
        return {
            "success": False,
            "text": "No speech detected. Please try again.",
            "engine": "none",
        }
    except OSError as e:
        logger.error("❌ Microphone error: %s", str(e))
        return {
            "success": False,
            "text": "Microphone not available. Please check your audio hardware.",
            "engine": "none",
        }

    # Transcribe using the configured engine
    if settings.WHISPER_ENABLED:
        return _transcribe_whisper(audio)
    else:
        return _transcribe_google(recognizer, audio)


def _transcribe_google(recognizer, audio) -> dict:
    """Transcribe audio using Google Web Speech API."""
    import speech_recognition as sr

    try:
        text = recognizer.recognize_google(audio)
        logger.info("✅ Google transcription: '%s'", text)
        return {
            "success": True,
            "text": text,
            "engine": "google",
        }
    except sr.UnknownValueError:
        return {
            "success": False,
            "text": "Could not understand the audio. Please speak clearly and try again.",
            "engine": "google",
        }
    except sr.RequestError as e:
        logger.error("❌ Google Speech API error: %s", str(e))
        return {
            "success": False,
            "text": "Speech recognition service is unavailable. Check your internet connection.",
            "engine": "google",
        }


def _transcribe_whisper(audio) -> dict:
    """Transcribe audio using faster-whisper (offline)."""
    import io
    import wave
    import tempfile
    import os

    model = _get_whisper_model()
    if model is None:
        # Fall back to Google if Whisper is unavailable
        return _transcribe_google(_get_recognizer(), audio)

    try:
        # Save audio to a temporary WAV file for Whisper
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_path = tmp_file.name
            wav_data = audio.get_wav_data()
            tmp_file.write(wav_data)

        # Transcribe with Whisper
        segments, info = model.transcribe(tmp_path, beam_size=5)
        text = " ".join([segment.text for segment in segments]).strip()

        # Clean up temp file
        os.unlink(tmp_path)

        if text:
            logger.info("✅ Whisper transcription: '%s'", text)
            return {
                "success": True,
                "text": text,
                "engine": "whisper",
            }
        else:
            return {
                "success": False,
                "text": "Could not understand the audio. Please try again.",
                "engine": "whisper",
            }

    except Exception as e:
        logger.error("❌ Whisper transcription error: %s", str(e))
        return {
            "success": False,
            "text": f"Whisper transcription failed: {str(e)}",
            "engine": "whisper",
        }
