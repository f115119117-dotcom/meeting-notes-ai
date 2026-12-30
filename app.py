import os
import re
import asyncio
import tempfile
import wave
import io

import av

import gradio as gr
import edge_tts
from dotenv import load_dotenv
from openai import OpenAI
from zhconv import convert as zh_convert

load_dotenv()


client = OpenAI(
    base_url=os.environ["LLM_API_URL"],
    api_key=os.environ["API_KEY"],
)
ASR_MODEL = os.getenv("ASR_MODEL_NAME", "Asr")
LLM_MODEL = os.getenv("MODEL_NAME", "Furen-large")

SYSTEM_PROMPT = """你是專業的會議記錄助理。根據逐字稿，用繁體中文（台灣用語）輸出，格式如下：

## 會議摘要
（3–5 句話）

## 重要決議
- ...

## 待辦事項
| 負責人 | 事項 | 期限 |
|---|---|---|

規則：
1. 逐字稿可能有口誤、贅字或中英混雜，請自行整理，保留英文專有名詞。
2. 只寫逐字稿中真的有提到的內容，不要編造。
3. 沒提到負責人或期限就填「未指定」。
4. 若沒有決議或待辦，寫「無」。"""


CHUNK_SECONDS = 60  # 長錄音每 60 秒切一段送出
RATE = 16000


def split_audio(path: str):
    """把任何格式的音檔轉成 16 kHz 單聲道 WAV，並切段（避免檔案太大）。"""
    resampler = av.AudioResampler(format="s16", layout="mono", rate=RATE)
    pcm = bytearray()
    with av.open(path) as container:
        for frame in container.decode(audio=0):
            for f in resampler.resample(frame):
                pcm += f.to_ndarray().tobytes()
    for f in resampler.resample(None):
        pcm += f.to_ndarray().tobytes()

    size = CHUNK_SECONDS * RATE * 2  # 16-bit = 每個取樣 2 bytes
    for i in range(0, len(pcm), size):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(bytes(pcm[i:i + size]))
        yield buf.getvalue()


def transcribe(path: str) -> str:
    texts = []
    for chunk in split_audio(path):
        result = client.audio.transcriptions.create(model=ASR_MODEL, file=("chunk.wav", chunk))
        texts.append(result.text)
    return zh_convert(" ".join(texts), "zh-tw")


def summarize(transcript: str) -> str:
    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"逐字稿：\n{transcript}"},
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content


def speak(markdown_text: str):
    """只念「會議摘要」段落，用 edge-tts（不需 key）。"""
    m = re.search(r"## 會議摘要\s*(.+?)(?:\n## |\Z)", markdown_text, re.S)
    text = (m.group(1) if m else markdown_text).strip()
    text = re.sub(r"[#*|\-]", " ", text)[:600]
    out = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False).name
    asyncio.run(edge_tts.Communicate(text, "zh-TW-HsiaoChenNeural").save(out))
    return out


def run(audio_path, read_aloud):
    if not audio_path:
        return "請先上傳或錄製音檔。", "", None
    try:
        transcript = transcribe(audio_path)
    except Exception as e:
        return f"語音辨識失敗：{e}", "", None
    if not transcript.strip():
        return "（沒有辨識到語音）", "", None
    try:
        notes = summarize(transcript)
    except Exception as e:
        return transcript, f"摘要失敗：{e}", None
    voice = None
    if read_aloud:
        try:
            voice = speak(notes)
        except Exception as e:
            notes += f"\n\n（語音朗讀失敗，可重試：{e}）"
    return transcript, notes, voice


with gr.Blocks(title="Meeting Notes AI") as demo:
    gr.Markdown("# 🎙️ Meeting Notes AI\n上傳或錄下會議，自動產生摘要與待辦事項")
    with gr.Row():
        with gr.Column():
            audio = gr.Audio(sources=["upload", "microphone"], type="filepath", label="會議錄音")
            read_aloud = gr.Checkbox(label="用語音念出摘要", value=True)
            btn = gr.Button("開始整理", variant="primary")
        with gr.Column():
            transcript_box = gr.Textbox(label="逐字稿", lines=8)
            notes_box = gr.Markdown(label="摘要與待辦")
            voice_out = gr.Audio(label="語音摘要", type="filepath")
    btn.click(run, [audio, read_aloud], [transcript_box, notes_box, voice_out])

if __name__ == "__main__":
    demo.launch()