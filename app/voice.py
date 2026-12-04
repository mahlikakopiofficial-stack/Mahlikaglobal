from pathlib import Path
import pyttsx3
from .config import settings

def create_voiceover(text, output_path):
    script = " ".join((text or "").split())
    if not script:
        raise RuntimeError("Narration text is empty.")
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    engine = None
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty("voices") or []
        hint = settings.voice_name_hint.strip().lower()
        selected = None
        if hint:
            selected = next((voice for voice in voices if hint in str(getattr(voice, "name", "")).lower()), None)
        if not selected:
            selected = next((voice for voice in voices if any(name in str(getattr(voice, "name", "")).lower()
                              for name in ("zira", "jenny", "aria", "samantha", "hazel"))), None)
        if not selected:
            selected = next((voice for voice in voices if "english" in str(getattr(voice, "name", "")).lower()), None)
        if selected:
            engine.setProperty("voice", selected.id)
        engine.setProperty("rate", settings.voice_rate)
        engine.save_to_file(script, str(target))
        engine.runAndWait()
    except Exception as exc:
        target.unlink(missing_ok=True)
        raise RuntimeError("Windows text-to-speech could not create narration. Check that an English Windows speech voice is installed.") from exc
    finally:
        if engine is not None:
            try:
                engine.stop()
            except Exception:
                pass
    if not target.is_file() or target.stat().st_size < 1024:
        target.unlink(missing_ok=True)
        raise RuntimeError("The installed Windows speech engine did not produce a usable narration file.")
    return target
