const fileInput = document.getElementById("fileInput");
const denoiseInput = document.getElementById("denoiseInput");
const uploadBtn = document.getElementById("uploadBtn");
const urlInput = document.getElementById("urlInput");
const urlBtn = document.getElementById("urlBtn");
const startRecBtn = document.getElementById("startRecBtn");
const stopRecBtn = document.getElementById("stopRecBtn");
const meta = document.getElementById("meta");
const jianpuText = document.getElementById("jianpuText");
const svgWrap = document.getElementById("svgWrap");
const downloadSvgBtn = document.getElementById("downloadSvgBtn");
const statusBadge = document.getElementById("statusBadge");
const statusText = document.getElementById("statusText");

let latestSvg = "";
let mediaRecorder = null;
let ws = null;
let chunks = [];

function setStatus(type, text) {
  statusBadge.className = `badge ${type}`;
  statusBadge.textContent =
    type === "busy" ? "处理中" : type === "success" ? "完成" : type === "error" ? "失败" : "空闲中";
  statusText.textContent = text;
}

function renderResult(data) {
  meta.textContent = JSON.stringify(
    {
      bpm: data.bpm,
      key_signature: data.key_signature,
      note_count: data.note_count,
      warnings: data.warnings,
      source: data.source,
    },
    null,
    2
  );
  jianpuText.value = data.jianpu_text || "";
  svgWrap.innerHTML = data.svg || "";
  latestSvg = data.svg || "";
  downloadSvgBtn.disabled = !latestSvg;
  setStatus("success", "已生成最终简谱");
}

function renderPartial(data) {
  meta.textContent = JSON.stringify(
    {
      mode: "partial",
      bpm: data.bpm,
      key_signature: data.key_signature,
      note_count: data.note_count,
    },
    null,
    2
  );
  jianpuText.value = data.jianpu_text || "";
  svgWrap.innerHTML = data.svg || "";
  setStatus("busy", "实时识别中（临时结果）");
}

uploadBtn.addEventListener("click", async () => {
  const file = fileInput.files?.[0];
  if (!file) {
    alert("请先选择文件");
    return;
  }
  const form = new FormData();
  form.append("file", file);
  form.append("denoise", denoiseInput.checked ? "true" : "false");

  uploadBtn.disabled = true;
  meta.textContent = "处理中...";
  setStatus("busy", "正在处理上传文件");
  try {
    const res = await fetch("/api/transcribe/upload", { method: "POST", body: form });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderResult(data);
  } catch (err) {
    meta.textContent = `上传转写失败: ${err.message}`;
    setStatus("error", "上传识别失败");
  } finally {
    uploadBtn.disabled = false;
  }
});

urlBtn.addEventListener("click", async () => {
  const url = urlInput.value.trim();
  if (!url) {
    alert("请输入链接");
    return;
  }
  urlBtn.disabled = true;
  meta.textContent = "处理中...";
  setStatus("busy", "正在处理链接音频");
  try {
    const res = await fetch("/api/transcribe/url", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    if (!res.ok) throw new Error(await res.text());
    renderResult(await res.json());
  } catch (err) {
    meta.textContent = `链接转写失败: ${err.message}`;
    setStatus("error", "链接识别失败");
  } finally {
    urlBtn.disabled = false;
  }
});

startRecBtn.addEventListener("click", async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    ws = new WebSocket(`ws://${location.host}/ws/realtime`);
    ws.binaryType = "arraybuffer";
    chunks = [];

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === "result") renderResult(msg.data);
        if (msg.type === "partial") renderPartial(msg.data);
        if (msg.type === "error") {
          meta.textContent = `实时识别失败: ${msg.message}`;
          setStatus("error", "实时识别失败");
        }
      } catch (_) {}
    };

    mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
    mediaRecorder.ondataavailable = async (event) => {
      if (event.data && event.data.size > 0 && ws && ws.readyState === WebSocket.OPEN) {
        ws.send(await event.data.arrayBuffer());
      }
    };
    mediaRecorder.start(250);

    startRecBtn.disabled = true;
    stopRecBtn.disabled = false;
    meta.textContent = "录音中（将持续返回临时简谱）...";
    setStatus("busy", "实时录音中");
  } catch (err) {
    meta.textContent = `无法开始录音: ${err.message}`;
    setStatus("error", "麦克风不可用或权限被拒绝");
  }
});

stopRecBtn.addEventListener("click", () => {
  if (mediaRecorder) mediaRecorder.stop();
  if (ws && ws.readyState === WebSocket.OPEN) ws.send("finalize");
  startRecBtn.disabled = false;
  stopRecBtn.disabled = true;
  meta.textContent = "已停止录音，正在识别...";
  setStatus("busy", "正在生成最终结果");
});

downloadSvgBtn.addEventListener("click", () => {
  if (!latestSvg) return;
  const blob = new Blob([latestSvg], { type: "image/svg+xml" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "jianpu.svg";
  a.click();
  URL.revokeObjectURL(url);
});

setStatus("idle", "等待输入");

