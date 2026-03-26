from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, HttpUrl


class UrlRequest(BaseModel):
    url: HttpUrl


class NoteEvent(BaseModel):
    start: float
    end: float
    pitch: int
    velocity: int = 100


class QuantizedNote(BaseModel):
    start_beat: float
    duration_beat: float
    pitch: int


class JianpuNote(BaseModel):
    symbol: str
    octave_dots_above: int = 0
    octave_dots_below: int = 0
    duration_line_count: int = 0
    dotted: bool = False
    start_beat: float = 0.0
    duration_beat: float = 1.0


class TranscriptionResponse(BaseModel):
    bpm: float
    key_signature: str
    jianpu_text: str
    svg: str
    note_count: int
    warnings: List[str]
    source: Optional[str] = None

