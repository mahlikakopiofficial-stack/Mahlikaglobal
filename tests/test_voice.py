import sys
import types
import wave
from app.voice import create_voiceover

def test_voiceover_uses_preferred_local_voice(tmp_path, monkeypatch):
    from app import config
    import app.voice as voice
    monkeypatch.setattr(config.settings, "voice_name_hint", "Zira")
    monkeypatch.setattr(config.settings, "voice_rate", 170)
    calls = {"properties": {}}

    class FakeEngine:
        def getProperty(self, name):
            if name == "voices":
                return [types.SimpleNamespace(name="Microsoft Zira Desktop", id="zira-id")]
            return None
        def setProperty(self, name, value):
            calls["properties"][name] = value
        def save_to_file(self, text, path):
            calls["text"] = text
            calls["path"] = path
            with wave.open(path, "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(22050)
                wav.writeframes(b"\\x00\\x00" * 22050)
        def runAndWait(self):
            pass
        def stop(self):
            pass

    monkeypatch.setattr(voice.pyttsx3, "init", lambda: FakeEngine())
    output = create_voiceover("Malika market update", tmp_path / "voice.wav")
    assert output.exists()
    assert calls["properties"]["voice"] == "zira-id"
    assert calls["properties"]["rate"] == 170
    assert "Malika" in calls["text"]
