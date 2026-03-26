from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import librosa
import numpy as np

from app.models import NoteEvent, QuantizedNote

BEAT_DURATIONS = np.array([4.0, 3.0, 2.0, 1.5, 1.0, 0.75, 0.5, 0.25], dtype=float)


def estimate_bpm(audio_wav: Path) -> float:
    y, sr = librosa.load(audio_wav, sr=None, mono=True)
    tempo, _beats = librosa.beat.beat_track(y=y, sr=sr)
    if isinstance(tempo, np.ndarray):
        tempo = float(tempo[0]) if len(tempo) else 120.0
    return float(tempo) if tempo else 120.0


def _nearest_duration_beat(duration_beat: float) -> Tuple[float, bool]:
    idx = int(np.argmin(np.abs(BEAT_DURATIONS - duration_beat)))
    nearest = float(BEAT_DURATIONS[idx])
    is_dotted = nearest in (3.0, 1.5, 0.75)
    return nearest, is_dotted


def quantize_notes(notes: List[NoteEvent], bpm: float) -> List[QuantizedNote]:
    if not notes:
        return []
    seconds_per_beat = 60.0 / bpm
    quantized: List[QuantizedNote] = []
    for n in notes:
        start_beat = round((n.start / seconds_per_beat) * 2) / 2
        duration_beat_raw = max(0.125, (n.end - n.start) / seconds_per_beat)
        duration_beat, _ = _nearest_duration_beat(duration_beat_raw)
        quantized.append(
            QuantizedNote(
                start_beat=max(0.0, start_beat),
                duration_beat=duration_beat,
                pitch=n.pitch,
            )
        )
    quantized.sort(key=lambda x: x.start_beat)
    return quantized

