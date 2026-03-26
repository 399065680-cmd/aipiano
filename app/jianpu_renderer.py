from __future__ import annotations

from typing import List

from app.models import JianpuNote


def to_jianpu_text(notes: List[JianpuNote], time_signature: tuple[int, int] = (4, 4)) -> str:
    numerator, denominator = time_signature
    beats_per_bar = numerator * (4.0 / denominator)
    chunks = []
    beat_sum = 0.0
    for idx, n in enumerate(notes):
        token = n.symbol
        if n.octave_dots_above:
            token += "." * n.octave_dots_above
        if n.octave_dots_below:
            token = "." * n.octave_dots_below + token
        if n.duration_line_count:
            token += "_" * n.duration_line_count
        if n.dotted:
            token += "."
        chunks.append(token)
        beat_sum += n.duration_beat
        if beats_per_bar > 0 and beat_sum >= beats_per_bar - 1e-6:
            chunks.append("|")
            beat_sum = max(0.0, beat_sum - beats_per_bar)
    return " ".join(chunks).strip()


def render_jianpu_svg(
    notes: List[JianpuNote],
    title: str = "Jianpu Output",
    time_signature: tuple[int, int] = (4, 4),
) -> str:
    numerator, denominator = time_signature
    beats_per_bar = numerator * (4.0 / denominator)
    width = 1200
    height = 240
    start_x = 30
    y = 120
    step_x = 42

    elements = [
        f'<text x="30" y="35" font-size="20" font-family="Arial">{title}</text>',
        f'<text x="30" y="60" font-size="15" font-family="Arial">拍号: {numerator}/{denominator}</text>',
        '<line x1="20" y1="80" x2="1180" y2="80" stroke="black" stroke-width="1"/>',
        '<line x1="20" y1="160" x2="1180" y2="160" stroke="black" stroke-width="1"/>',
    ]

    beat_sum = 0.0
    for i, note in enumerate(notes):
        x = start_x + i * step_x
        elements.append(
            f'<text x="{x}" y="{y}" font-size="28" font-family="Arial">{note.symbol}</text>'
        )
        for d in range(note.octave_dots_above):
            dot_y = y - 24 - (d * 8)
            elements.append(f'<circle cx="{x + 7}" cy="{dot_y}" r="2.5" fill="black"/>')
        for d in range(note.octave_dots_below):
            dot_y = y + 10 + (d * 8)
            elements.append(f'<circle cx="{x + 7}" cy="{dot_y}" r="2.5" fill="black"/>')
        for l in range(note.duration_line_count):
            line_y = y + 16 + (l * 5)
            elements.append(
                f'<line x1="{x - 2}" y1="{line_y}" x2="{x + 18}" y2="{line_y}" stroke="black" stroke-width="1.3"/>'
            )
        if note.dotted:
            elements.append(f'<circle cx="{x + 22}" cy="{y - 8}" r="2" fill="black"/>')

        beat_sum += note.duration_beat
        if beats_per_bar > 0 and beat_sum >= beats_per_bar - 1e-6:
            bar_x = x + 25
            elements.append(
                f'<line x1="{bar_x}" y1="84" x2="{bar_x}" y2="156" stroke="black" stroke-width="1.5"/>'
            )
            beat_sum = max(0.0, beat_sum - beats_per_bar)

    body = "\n".join(elements)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">\n'
        f"{body}\n"
        "</svg>"
    )

