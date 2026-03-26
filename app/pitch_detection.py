from __future__ import annotations

from pathlib import Path
from typing import List

from app.models import NoteEvent


def detect_notes_with_basic_pitch(audio_wav: Path) -> List[NoteEvent]:
    from basic_pitch.inference import predict

    _model_output, _midi_data, note_events = predict(str(audio_wav))
    notes: List[NoteEvent] = []
    for event in note_events:
        if len(event) < 3:
            continue
        start, end, pitch = event[:3]
        velocity = int(event[3]) if len(event) > 3 else 100
        notes.append(
            NoteEvent(
                start=float(start),
                end=float(end),
                pitch=int(pitch),
                velocity=velocity,
            )
        )
    notes.sort(key=lambda x: x.start)
    return notes

