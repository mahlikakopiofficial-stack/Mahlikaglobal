import math
import subprocess
import wave
from pathlib import Path
from uuid import uuid4
import imageio_ffmpeg

def _select_h264_encoder(ffmpeg):
    try:
        probe = subprocess.run(
            [ffmpeg, "-hide_banner", "-encoders"],
            capture_output=True, text=True, timeout=30, check=False
        )
    except Exception as exc:
        raise RuntimeError("Could not inspect the bundled FFmpeg encoders.") from exc
    if probe.returncode != 0:
        raise RuntimeError("The bundled FFmpeg executable could not list its encoders.")
    available = set()
    for line in (probe.stdout or "").splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[0][:1] == "V":
            available.add(fields[1])
    for name in ("libx264", "h264_nvenc", "h264_qsv", "h264_mf", "libopenh264", "h264_amf"):
        if name in available:
            return name
    raise RuntimeError("This FFmpeg build has no supported H.264 encoder. Install a compatible FFmpeg build or set IMAGEIO_FFMPEG_EXE.")

def _audio_duration(audio_path):
    try:
        with wave.open(str(audio_path), "rb") as wav:
            frames, rate = wav.getnframes(), wav.getframerate()
            if rate > 0:
                return frames / float(rate)
    except (wave.Error, OSError):
        pass
    return 0.0

def create_vertical_video(image_path, duration_seconds=20, voiceover_path=None):
    source = Path(image_path)
    if not source.is_file():
        raise RuntimeError("The graphic image file was not found.")
    if not 8 <= int(duration_seconds) <= 60:
        raise RuntimeError("Video duration must be between 8 and 60 seconds.")
    narration = Path(voiceover_path) if voiceover_path else None
    if narration and not narration.is_file():
        raise RuntimeError("The narration audio file was not found.")
    final_duration = int(duration_seconds)
    if narration:
        final_duration = max(final_duration, int(math.ceil(_audio_duration(narration) + 2)))
        if final_duration > 60:
            raise RuntimeError("The generated narration exceeds the 60-second short-video limit.")

    output_dir = Path("media") / "uploads"
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / ("mahlika_short_" + uuid4().hex + ".mp4")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    encoder = _select_h264_encoder(ffmpeg)
    filter_graph = (
        "[0:v]split=2[bg][fg];"
        "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,boxblur=30:10[background];"
        "[fg]scale=972:1215:force_original_aspect_ratio=decrease[foreground];"
        "[background][foreground]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]"
    )
    command = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-framerate", "25", "-i", str(source)
    ]
    if narration:
        command += ["-i", str(narration)]
        audio_map = ["-map", "1:a", "-af", "apad=pad_dur=1"]
    else:
        command += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
        audio_map = ["-map", "1:a"]
    command += [
        "-filter_complex", filter_graph, "-map", "[v]", *audio_map,
        "-t", str(final_duration), "-r", "25",
        "-c:v", encoder, "-b:v", "2500k", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart",
        str(target)
    ]
    if encoder == "libx264":
        command[command.index("-c:v") + 2:command.index("-c:v") + 2] = ["-preset", "veryfast"]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=240, check=False)
    except subprocess.TimeoutExpired as exc:
        target.unlink(missing_ok=True)
        raise RuntimeError("Video generation exceeded the four-minute limit.") from exc
    if result.returncode != 0 or not target.is_file() or target.stat().st_size == 0:
        target.unlink(missing_ok=True)
        detail = (result.stderr or "FFmpeg did not create an output video.")[-500:]
        raise RuntimeError("Video generation failed: " + detail)
    return target
