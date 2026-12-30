import asyncio
import edge_tts

A = "zh-TW-YunJheNeural"    # 男聲
B = "zh-TW-HsiaoYuNeural"   # 女聲

LINES = [
    (A, "好，我們開始開會。今天討論期末的校園市集。"),
    (B, "市集的日期確定了嗎？"),
    (A, "決定了，一月十五號，地點在圖書館前廣場。"),
    (B, "那海報誰來做？"),
    (A, "小明負責海報設計，下週五前完成。小美負責聯絡攤商，這個月底前回報。"),
    (B, "預算呢？"),
    (A, "預算下次會議再討論。另外，報名表單用 Google Form，但還沒決定誰來做。"),
]


async def main():
    with open("test_meeting.mp3", "wb") as f:
        for voice, text in LINES:
            async for chunk in edge_tts.Communicate(text, voice).stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
    print("完成：test_meeting.mp3")


asyncio.run(main())