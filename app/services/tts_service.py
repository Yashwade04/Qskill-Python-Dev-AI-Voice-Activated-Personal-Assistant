"""
Text-to-Speech (TTS) Service

Converts text responses into spoken audio using pyttsx3.
Includes configurable voice properties and graceful error handling.
"""

import logging
import threading

logger = logging.getLogger(__name__)

# Module-level TTS engine (lazy initialization)
_engine = None
_engine_lock = threading.Lock()


def _get_engine():
    """
    Lazily initialize the pyttsx3 TTS engine.
    Thread-safe to prevent concurrent initialization issues.
    """
    global _engine
    if _engine is None:
        with _engine_lock:
            if _engine is None:  # Double-check locking
                try:
                    import pyttsx3
                    _engine = pyttsx3.init()

                    # Configure voice properties
                    _engine.setProperty("rate", 175)     # Speech rate (words per minute)
                    _engine.setProperty("volume", 0.9)   # Volume (0.0 to 1.0)

                    # Try to set a female voice if available
                    voices = _engine.getProperty("voices")
                    if len(voices) > 1:
                        _engine.setProperty("voice", voices[1].id)  # Usually female voice

                    logger.info("✅ TTS engine initialized successfully")

                except Exception as e:
                    logger.warning("⚠️ TTS engine initialization failed: %s", str(e))
                    return None
    return _engine


def speak(text: str, blocking: bool = True) -> bool:
    """
    Convert text to speech and play it through the speakers.

    Args:
        text: The text to speak.
        blocking: If True, wait for speech to complete. If False, return immediately.

    Returns:
        True if speech was successful, False if TTS is unavailable.
    """
    engine = _get_engine()

    if engine is None:
        logger.warning("⚠️ TTS unavailable — text not spoken: '%s'", text[:100])
        return False

    try:
        if blocking:
            engine.say(text)
            engine.runAndWait()
        else:
            # Run TTS in a separate thread for non-blocking operation
            thread = threading.Thread(
                target=_speak_threaded,
                args=(text,),
                daemon=True,
            )
            thread.start()

        logger.info("🔊 Spoke: '%s'", text[:100])
        return True

    except Exception as e:
        logger.error("❌ TTS error: %s", str(e))
        # Reset engine on error so it re-initializes next time
        _reset_engine()
        return False


def _speak_threaded(text: str) -> None:
    """Speak text in a separate thread (for non-blocking TTS)."""
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.setProperty("rate", 175)
        engine.setProperty("volume", 0.9)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        logger.error("❌ Threaded TTS error: %s", str(e))


def _reset_engine() -> None:
    """Reset the TTS engine to allow re-initialization."""
    global _engine
    with _engine_lock:
        try:
            if _engine:
                _engine.stop()
        except Exception:
            pass
        _engine = None


def is_available() -> bool:
    """Check if TTS engine is available on this system."""
    return _get_engine() is not None
