from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

import ffmpeg
import yt_dlp


def extract_wav_from_media(input_path: Path, sample_rate: int = 22050) -> Path:
    output_file = Path(tempfile.mkstemp(suffix=".wav")[1])
    (
        ffmpeg.input(str(input_path))
        .output(str(output_file), ac=1, ar=sample_rate, format="wav")
        .overwrite_output()
        .run(quiet=True)
    )
    return output_file


def download_audio_from_url(url: str) -> Path:
    temp_dir = Path(tempfile.mkdtemp(prefix="music_url_"))
    outtmpl = str(temp_dir / "%(id)s.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        downloaded = Path(ydl.prepare_filename(info))
    return downloaded


def url_to_wav(url: str, sample_rate: int = 22050) -> Path:
    media_file = download_audio_from_url(url)
    return extract_wav_from_media(media_file, sample_rate=sample_rate)


def optional_denoise(input_wav: Path, enabled: bool = False) -> Path:
    if not enabled:
        return input_wav
    try:
        import librosa
        import noisereduce as nr
        import soundfile as sf
    except Exception:
        return input_wav

    audio, sr = librosa.load(input_wav, sr=None, mono=True)
    reduced = nr.reduce_noise(y=audio, sr=sr)
    out_file = Path(tempfile.mkstemp(suffix=".wav")[1])
    sf.write(out_file, reduced, sr)
    return out_file

