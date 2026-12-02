"""Record the demo character lines with free edge-tts voices."""
import asyncio, json, subprocess, sys
from pathlib import Path
import edge_tts
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "work"); OUT.mkdir(exist_ok=True)
LINES = [
 ("pip", "en-US-AnaNeural", "+5%", "+10Hz", "Pop! Look! The valley lights are twinkling for Christmas!"),
 ("pop", "en-US-AnaNeural", "+15%", "+45Hz", "Ooh! Let's count them together!"),
 ("barnaby", "en-US-GuyNeural", "-12%", "-18Hz", "One... two... three big cozy hugs!"),
 ("flick", "en-US-AnaNeural", "+30%", "+25Hz", "Too slow! I already counted a hundred!"),
 ("pip", "en-US-AnaNeural", "+5%", "+10Hz", "Come watch our whole adventure, The Lost Star!"),
 ("all", "en-US-AnaNeural", "+10%", "+20Hz", "Pip and Pop!"),
]
async def main():
    out = []
    for i, (c, v, r, p, t) in enumerate(LINES):
        mp3, wav = OUT / f"l{i}.mp3", OUT / f"l{i}.wav"
        await edge_tts.Communicate(t, v, rate=r, pitch=p).save(str(mp3))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", "44100", str(wav)], check=True)
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]))
        out.append({"char": c, "text": t, "wav": str(wav), "dur": d})
    json.dump(out, open(OUT / "lines.json", "w"), indent=1)
asyncio.run(main())
