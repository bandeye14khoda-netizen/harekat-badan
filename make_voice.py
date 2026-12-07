# Makes the AI voice for the lesson pages. Each file is named from its text, so an edited text never gets an old voice.
# Voice: fa-IR-DilaraNeural (female) or fa-IR-FaridNeural (male).  Change VOICE below if you like.
import asyncio, json, os
import edge_tts

VOICE = os.environ.get("VOICE", "fa-IR-DilaraNeural")
RATE = os.environ.get("RATE", "-5%")        # a little slower is easier for children

def vname(t):
    h = 0x811c9dc5
    for b in t.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xffffffff
    return "v_%08x.mp3" % h

async def main():
    items = json.load(open("texts.json", encoding="utf-8"))
    for it in items:
        f = vname(it["text"])
        if os.path.exists(f) and os.path.getsize(f) > 2000:
            continue                          # already made
        for attempt in range(4):
            try:
                await edge_tts.Communicate(it["text"], VOICE, rate=RATE).save(f)
                print("ok", f)
                break
            except Exception as e:
                print("retry", f, e)
                await asyncio.sleep(3)

asyncio.run(main())
