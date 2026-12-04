from pathlib import Path
import wave
from PIL import Image
from app.video import create_vertical_video

def _fake_subprocess(video, monkeypatch):
    commands = []
    monkeypatch.setattr(video.imageio_ffmpeg, "get_ffmpeg_exe", lambda: "ffmpeg-test")

    class Completed:
        returncode = 0
        stderr = ""
        stdout = " V..... libx264 H.264 encoder"

    def fake_run(command, capture_output, text, timeout, check):
        commands.append(command)
        if "-encoders" in command:
            return Completed()
        target = Path(command[-1])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"fake mp4")
        return Completed()

    monkeypatch.setattr(video.subprocess, "run", fake_run)
    return commands

def test_video_generator_builds_silent_mp4_output(tmp_path, monkeypatch):
    import app.video as video
    source = tmp_path / "card.png"
    Image.new("RGB", (1080, 1350), "black").save(source)
    commands = _fake_subprocess(video, monkeypatch)
    monkeypatch.chdir(tmp_path)
    result = create_vertical_video(source)
    assert result.exists()
    assert result.suffix == ".mp4"
    assert result.read_bytes() == b"fake mp4"
    assert "anullsrc=channel_layout=stereo:sample_rate=44100" in commands[-1]

def test_video_generator_maps_voiceover_audio(tmp_path, monkeypatch):
    import app.video as video
    source = tmp_path / "card.png"
    voice = tmp_path / "voice.wav"
    Image.new("RGB", (1080, 1350), "black").save(source)
    with wave.open(str(voice), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(22050)
        wav.writeframes(bytes(44100))
    commands = _fake_subprocess(video, monkeypatch)
    monkeypatch.chdir(tmp_path)
    result = create_vertical_video(source, 20, voice)
    command = commands[-1]
    assert result.exists()
    assert str(voice) in command
    assert "-af" in command
    assert "apad=pad_dur=1" in command
    assert "anullsrc=channel_layout=stereo:sample_rate=44100" not in command
