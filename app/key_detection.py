from __future__ import annotations

from collections import Counter
from typing import List, Tuple

from app.models import JianpuNote, QuantizedNote

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJOR_SCALE_INTERVALS = [0, 2, 4, 5, 7, 9, 11]


def detect_key_signature(quantized_notes: List[QuantizedNote]) -> str:
    if not quantized_notes:
        return "C major"
    pitch_classes = [n.pitch % 12 for n in quantized_notes]
    most_common_pc = Counter(pitch_classes).most_common(1)[0][0]
    return f"{NOTE_NAMES[most_common_pc]} major"


def _degree_from_pitch(pitch: int, tonic_pc: int) -> Tuple[str, int, int]:
    pc = pitch % 12
    octave = (pitch // 12) - 1
    rel = (pc - tonic_pc) % 12

    if rel in MAJOR_SCALE_INTERVALS:
        degree = MAJOR_SCALE_INTERVALS.index(rel) + 1
        accidental = ""
    else:
        lower = max([x for x in MAJOR_SCALE_INTERVALS if x < rel], default=0)
        degree = MAJOR_SCALE_INTERVALS.index(lower) + 1
        accidental = "#"

    symbol = f"{accidental}{degree}"
    octave_offset = octave - 4
    above = max(0, octave_offset)
    below = max(0, -octave_offset)
    return symbol, above, below


def to_jianpu_notes(quantized_notes: List[QuantizedNote], key_signature: str) -> List[JianpuNote]:
    tonic = key_signature.split()[0]
    tonic_pc = NOTE_NAMES.index(tonic) if tonic in NOTE_NAMES else 0

    out: List[JianpuNote] = []
    for n in quantized_notes:
        symbol, above, below = _degree_from_pitch(n.pitch, tonic_pc)
        duration_line_count = 0
        dotted = False
        if n.duration_beat <= 0.25:
            duration_line_count = 2
        elif n.duration_beat <= 0.5:
            duration_line_count = 1
        elif n.duration_beat in (1.5, 3.0):
            dotted = True
        out.append(
            JianpuNote(
                symbol=symbol,
                octave_dots_above=above,
                octave_dots_below=below,
                duration_line_count=duration_line_count,
                dotted=dotted,
                start_beat=n.start_beat,
                duration_beat=n.duration_beat,
            )
        )
    return out

