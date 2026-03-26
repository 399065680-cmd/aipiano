# Music to Jianpu MVP

将视频/音频中的钢琴单旋律识别为初学者可读的简谱（数字谱）。

## 功能

- 本地音频/视频上传转写
- 视频链接转写（基于 `yt-dlp`）
- 实时麦克风录音并通过 WebSocket 识别
- 输出简谱文本与 SVG（可导出）

## 技术栈

- FastAPI
- Spotify Basic-Pitch
- librosa
- music21
- ffmpeg + yt-dlp

## 本地运行

1. 安装 Python 3.10+ 和 FFmpeg（确保 `ffmpeg` 命令可用）。
2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 启动服务：

```bash
uvicorn app.main:app --reload
```

4. 访问：

- http://127.0.0.1:8000/

## API

- `POST /api/transcribe/upload`
  - FormData: `file`（必填）, `denoise`（可选）
- `POST /api/transcribe/url`
  - JSON: `{"url":"https://..." }`
- `GET /health`
- `WS /ws/realtime`

## 注意事项

- 当前版本聚焦钢琴单旋律，若输入包含明显和弦/复调，简谱质量会下降。
- 实时录音链路在浏览器端通常输出 `webm/opus`，后端会统一转码处理。

