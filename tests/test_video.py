from pathlib import Path
from PIL import Image
from app.video import create_vertical_video

def test_video_generator_builds_mp4_output(tmp_path, monkeypatch):
    import app.video as video
    source = tmp_path / "card.png"
    Image.new("RGB", (1080, 1350), "black").save(source)
    monkeypatch.setattr(video.imageio_ffmpeg, "get_ffmpeg_exe", lambda: "ffmpeg-test")

    class Completed:
        returncode = 0
        stderr = ""
        stdout = ""

    def fake_run(command, capture_output, text, timeout, check):
        if "-encoders" in command:
            result = Completed()
            result.stdout = " V..... libx264 H.264 encoder"
            return result
        target = Path(command[-1])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"fake mp4")
        return Completed()

    monkeypatch.setattr(video.subprocess, "run", fake_run)
    monkeypatch.chdir(tmp_path)
    result = create_vertical_video(source)
    assert result.exists()
    assert result.suffix == ".mp4"
    assert result.read_bytes() == b"fake mp4"
