# Meeting Notes AI: From a Recording to Action Items

> A speech app that turns a Chinese meeting recording into a summary, decisions and a to-do list, for students and small teams who do not want to take notes by hand.

## Demo Video

[![Watch the demo video](https://img.youtube.com/vi/VIDEO_ID/hqdefault.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)

## Screenshots

**Main screen**

![Main screen](images/screen1.png)

**A short recording (29 seconds):** transcript, summary and spoken summary

![Notes from a short recording](images/screen2-短語音.png)

**A long recording (5 minutes 7 seconds):** transcript and summary

![Transcript and summary of a long recording](images/screen3-長語音(1).png)

**The same long recording:** key decisions and to-do table

![Decisions and to-do table](images/screen3-長語音(2).png)

## 1. The Problem and Who It Is For

| | |
|---|---|
| The situation | A group finishes a meeting and someone has to write down what was decided. |
| Who uses it | Students in group projects, clubs and small teams who meet in Chinese. |
| The problem today | Taking notes distracts from the discussion, and replaying a recording is slow. Tasks and deadlines get lost. |
| My goal | Upload or record a meeting and get structured notes with one click. |
| Its strengths | One screen, Traditional Chinese output, a to-do table with owner and deadline, and a spoken summary. |

## 2. What It Does

- Record with the microphone or upload an audio file.
- Show the transcript in Traditional Chinese.
- Write a summary, the key decisions and a to-do table (owner, task, deadline).
- Read the summary aloud.
- Handle long recordings by splitting them into 60-second parts.

## 3. How It Works

### System architecture

```mermaid
flowchart LR
    A[Microphone or audio file] --> B[PyAV: 16 kHz mono WAV, 60 s parts]
    B --> C[School iAI Asr<br/>Whisper large-v3-turbo]
    C --> D[zhconv: Traditional Chinese]
    D --> E[Furen-large LLM]
    E --> F[Summary, decisions, to-do table]
    F --> G[edge-tts: spoken summary]
```

The app converts the audio and splits it into small parts. Each part is transcribed by the school's Whisper service, and the joined text is converted to Traditional Chinese. Furen-large turns the transcript into notes with a fixed format and is told not to invent information. edge-tts reads the summary section with a synthetic Taiwanese Mandarin voice.

### Technologies and frameworks

| | What I used |
|---|---|
| Language | Python 3.10 |
| Speech models and APIs | School iAI Asr (speech to text), edge-tts (text to speech) |
| LLM | Furen-large through the OpenAI library |
| User interface | Gradio |
| Other libraries | PyAV, zhconv, python-dotenv |
| Where it runs | My Windows laptop (the models run on online services) |

### The hardest part

Short recordings worked, but a recording of about 5 minutes was rejected by the speech service with "Invalid or unsupported audio file". The likely cause was the file size. I now convert every input to 16 kHz mono WAV, split it into 60-second parts, transcribe each part and join the text.

## 4. Results

- **What works well**: A short recording and a 5-minute recording can both be processed. The app produces a Traditional Chinese transcript, structured notes and a spoken summary. From the 5-minute recording it listed 7 decisions and 6 tasks, and marked the owner and deadline as not specified.
- **What does not work well yet, and why**: Some words can be transcribed wrongly, and the summary then repeats the mistake. Parts are cut every 60 seconds, so a word at the boundary may be split. The app does not identify who is speaking.
- **Speed**: (Measure it: a 30-second recording takes about __ s, and a 5-minute recording takes about __ s.)
- **What I would add next**: Cut at silent moments, identify speakers, and export the notes as a file.

## 5. How to Run It

1. Install the packages: `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and put in your own API key. **Never upload `.env`.**
3. Run `python app.py`, then open the link it prints (usually http://127.0.0.1:7860).

You need an internet connection, a school iAI API key, and a microphone if you want to record.

## 6. AI Tools Used

- Claude: debugging, the long-recording feature and the draft of this README.

## 7. References and Credits

- **Papers**: [Robust Speech Recognition via Large-Scale Weak Supervision (Whisper)](https://arxiv.org/abs/2212.04356)
- **Documentation**: [Gradio](https://www.gradio.app/docs), [PyAV](https://pyav.org/docs/stable/), [OpenAI Python library](https://github.com/openai/openai-python)
- **Models and services**: [School iAI](https://www.iai.nkust.edu.tw/) (Asr, Furen-large), [edge-tts](https://github.com/rany2/edge-tts), [zhconv](https://github.com/gumblex/zhconv)
- **Data**: The screenshots show recordings of a class explanation and of advice on a project presentation.
- **Voices**: Real recorded speech for input; a synthetic edge-tts voice for the spoken summary.
- **Course material**: [Term project guide](https://github.com/dr-chenglung/term-project-guide)
