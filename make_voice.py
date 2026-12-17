# Makes the AI voice for every text in texts.json (file names come from the text itself).
# First choice: Microsoft voice fa-IR-DilaraNeural (female) / fa-IR-FaridNeural (male).
# If that service refuses, Google's Persian voice is used instead, so the app is never silent.
import asyncio, json, os, sys

VOICE = os.environ.get("VOICE", "fa-IR-DilaraNeural")
RATE = os.environ.get("RATE", "-5%")        # a little slower is easier for children

def vname(t):
    h = 0x811c9dc5
    for b in t.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xffffffff
    return "v_%08x.mp3" % h

async def edge(text, f):
    import edge_tts
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(f)

def google(text, f):
    from gtts import gTTS
    gTTS(text, lang="fa").save(f)

def good(f):
    return os.path.exists(f) and os.path.getsize(f) > 2000

async def main():
    items = json.load(open("texts.json", encoding="utf-8"))
    made = failed = 0
    for it in items:
        f = vname(it["text"])
        if good(f):
            continue
        for attempt in range(3):
            try:
                await edge(it["text"], f)
                if good(f):
                    break
            except Exception as e:
                print("edge-tts failed:", f, repr(e)[:160])
                await asyncio.sleep(2)
        if not good(f):
            try:
                google(it["text"], f)
                print("google voice used:", f)
            except Exception as e:
                print("google voice failed:", f, repr(e)[:160])
        if good(f):
            made += 1
        else:
            failed += 1
            if os.path.exists(f):
                os.remove(f)
    print("voice files made: %d, failed: %d" % (made, failed))
    if made == 0 and failed > 0:
        sys.exit(1)                           # shows a red mark in the build log

asyncio.run(main())
