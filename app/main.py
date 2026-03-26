from __future__ import annotations

import asyncio
import json
import tempfile
from pathlib import Path
from typing import Dict, List

from fastapi import FastAPI, File, Form, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.audio_extraction import extract_wav_from_media
from app.models import TranscriptionResponse, UrlRequest
from app.pipeline import transcribe_from_url, transcribe_media_file, transcribe_wav

app = FastAPI(title="Music to Jianpu MVP", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/api/transcribe/upload", response_model=TranscriptionResponse)
async def transcribe_upload(
    file: UploadFile = File(...),
    denoise: bool = Form(False),
) -> TranscriptionResponse:
    data = await file.read()
    return transcribe_media_file(data, filename=file.filename or "upload.bin", denoise=denoise)


@app.post("/api/transcribe/url", response_model=TranscriptionResponse)
def transcribe_url(payload: UrlRequest) -> TranscriptionResponse:
    return transcribe_from_url(str(payload.url))


@app.websocket("/ws/realtime")
async def realtime_transcribe(ws: WebSocket) -> None:
    await ws.accept()
    chunks: List[bytes] = []
    chunk_count = 0
    partial_every = 8
    try:
        while True:
            message = await ws.receive()
            if "bytes" in message and message["bytes"] is not None:
                chunks.append(message["bytes"])
                chunk_count += 1
                await ws.send_text(json.dumps({"type": "chunk_ack", "size": len(message["bytes"])}))
                if chunk_count % partial_every == 0 and len(chunks) >= partial_every:
                    temp_media = Path(tempfile.mkstemp(suffix=".webm")[1])
                    temp_media.write_bytes(b"".join(chunks))
                    try:
                        temp_wav = extract_wav_from_media(temp_media)
                        partial = transcribe_wav(temp_wav, source="realtime-partial")
                        await ws.send_text(
                            json.dumps({"type": "partial", "data": partial.model_dump()})
                        )
                    except Exception:
                        pass
            elif "text" in message and message["text"] == "finalize":
                temp_media = Path(tempfile.mkstemp(suffix=".webm")[1])
                temp_media.write_bytes(b"".join(chunks))
                try:
                    temp_wav = extract_wav_from_media(temp_media)
                    result = transcribe_wav(temp_wav, source="realtime")
                    await ws.send_text(json.dumps({"type": "result", "data": result.model_dump()}))
                except Exception as exc:
                    await ws.send_text(json.dumps({"type": "error", "message": str(exc)}))
                chunks.clear()
                chunk_count = 0
            await asyncio.sleep(0.001)
    except WebSocketDisconnect:
        return


@app.get("/")
def index() -> HTMLResponse:
    html_path = Path("static/index.html")
    if not html_path.exists():
        return HTMLResponse("<h2>Frontend not built yet.</h2>", status_code=200)
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


app.mount("/static", StaticFiles(directory="static"), name="static")

