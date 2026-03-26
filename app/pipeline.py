from __future__ import annotations

import tempfile
from pathlib import Path
from typing import List, Optional, Tuple

from app.audio_extraction import extract_wav_from_media, optional_denoise, url_to_wav
from app.jianpu_renderer import render_jianpu_svg, to_jianpu_text
from app.key_detection import detect_key_signature, to_jianpu_notes
from app.models import TranscriptionResponse
from app.pitch_detection import detect_notes_with_basic_pitch
from app.rhythm_quantization import estimate_bpm, quantize_notes


def _save_upload_to_temp(data: bytes, suffix: str = ".bin") -> Path:
    path = Path(tempfile.mkstemp(suffix=suffix)[1])
    path.write_bytes(data)
    return path


def transcribe_media_file(
    file_bytes: bytes,
    filename: str,
    denoise: bool = False,
) -> TranscriptionResponse:
    source_path = _save_upload_to_temp(file_bytes, suffix=Path(filename).suffix or ".bin")
    wav_path = extract_wav_from_media(source_path)
    wav_path = optional_denoise(wav_path, enabled=denoise)
    return transcribe_wav(wav_path, source=filename)


def transcribe_from_url(url: str, denoise: bool = False) -> TranscriptionResponse:
    wav_path = url_to_wav(url)
    wav_path = optional_denoise(wav_path, enabled=denoise)
    return transcribe_wav(wav_path, source=url)


def transcribe_wav(wav_path: Path, source: Optional[str] = None) -> TranscriptionResponse:
    warnings: List[str] = []
    notes = detect_notes_with_basic_pitch(wav_path)
    if not notes:
        warnings.append("未检测到有效音符，请尝试更清晰的单旋律钢琴片段。")
    bpm = estimate_bpm(wav_path)
    quantized = quantize_notes(notes, bpm=bpm)
    key_signature = detect_key_signature(quantized)
    jianpu_notes = to_jianpu_notes(quantized, key_signature)
    jianpu_text = to_jianpu_text(jianpu_notes)
    svg = render_jianpu_svg(jianpu_notes, title=f"Jianpu - {key_signature}")
    return TranscriptionResponse(
        bpm=round(bpm, 2),
        key_signature=key_signature,
        jianpu_text=jianpu_text,
        svg=svg,
        note_count=len(jianpu_notes),
        warnings=warnings,
        source=source,
    )

