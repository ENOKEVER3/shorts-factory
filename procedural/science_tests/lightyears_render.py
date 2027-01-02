"""Build the unapproved 'light-years' 3D science test: measured voice -> cue-timed frames -> mixed MP4.

Run from shorts-factory/. Nothing is written into the repository, uploaded or queued.
  python procedural/science_tests/lightyears_render.py voice
  python procedural/science_tests/lightyears_render.py stills            # nine stages + contact sheet
  python procedural/science_tests/lightyears_render.py frames --budget 540   # resumable; repeat until complete
  python procedural/science_tests/lightyears_render.py finish
  python procedural/science_tests/lightyears_render.py qa                # nine numbered frames from the finished MP4
Needs: pinned three@0.170.0 (procedural/package.json) (default: procedural/node_modules; --three overrides), kokoro-onnx, Chromium, FFmpeg.
"""
from __future__ import annotations
import argparse, base64, hashlib, io, json, math, os, shutil, subprocess, sys, threading, time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from multiprocessing import get_context
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RECORD, TAIL, FPS, W, H = 'e-038-light-years-past', 1.2, 24, 720, 1280
VOICE = {'kokoro': True, 'kokoro_voice': 'am_adam', 'kokoro_speed': 1.0}
FREE_ONLY = {'providers': {'enabled_paid': [], 'daily_limit_usd': 0, 'monthly_limit_usd': 0, 'max_paid_calls_per_video': 0}}
THREADS = '2'
# With Kokoro am_adam at natural speed the source script plus the distance detail measures 45.6 s, short of the 50-55 s target.
# This isolated draft adds three factual details instead of slowing the voice; the live script bank is untouched.
DRAFT_EDITS = {2: ('sunlight is about eight minutes old.', 'sunlight is about eight minutes old, so if the Sun vanished, you would not know for eight minutes.'),
               4: ('about two and a half million years ago.', 'about two and a half million years ago, long before modern humans existed.'),
               7: ('during one full year.', 'during one full year, about nine and a half trillion kilometers.')}


def record() -> dict:
    data = json.loads((ROOT / 'content/scripts_flagship.json').read_text())
    rows = data if isinstance(data, list) else next(v for v in data.values() if isinstance(v, list))
    return next(r for r in rows if r['id'] == RECORD)


def narration_lines() -> list[str]:
    lines = list(record()['sentences'])
    for i, (old, new) in DRAFT_EDITS.items():
        if not lines[i].endswith(old): raise SystemExit('The source sentence changed; review the draft edit.')
        lines[i] = lines[i][:-len(old)] + new
    return lines


def timeline(work: Path) -> dict:
    return json.loads((work / 'timeline.json').read_text())


def voice(work: Path) -> dict:
    sys.path.insert(0, str(ROOT))
    from src import tts
    lines = narration_lines()
    path, rows, engine = tts.synthesize(lines, work / 'voice', VOICE, FREE_ONLY)
    if engine != 'kokoro':
        raise SystemExit(f'Expected the Kokoro voice, got {engine}.')
    end = rows[-1][1]
    data = {'record': RECORD, 'engine': engine, **VOICE, 'narration_seconds': round(end, 3), 'total': math.ceil((end + TAIL) * FPS) / FPS,
            'cues': [round(r[0], 4) for r in rows], 'sentences': [{'start': round(a, 3), 'end': round(b, 3), 'text': s} for a, b, s in rows]}
    data['cues'].append(data['total']); data['frames'] = round(data['total'] * FPS)
    (work / 'timeline.json').write_text(json.dumps(data, indent=2))
    stamp = lambda x: f'{int(x // 3600):02d}:{int(x // 60 % 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}'
    (work / 'narration.srt').write_text('\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n' for i, (a, b, s) in enumerate(rows, 1)))
    print(json.dumps({k: data[k] for k in ('narration_seconds', 'total', 'frames', 'cues')})); return data


class Handler(SimpleHTTPRequestHandler):
    three: Path
    def translate_path(self, path):
        p = path.split('?')[0].lstrip('/')
        for prefix, base in (('three/', self.three / 'node_modules/three'), ('fonts/', ROOT / 'assets/fonts'), ('sans/', Path('/usr/share/fonts/noto'))):
            if p.startswith(prefix): return str(base / p[len(prefix):])
        return str(HERE / p)
    def log_message(self, *a): pass


def page_for(play, three: Path, cues):
    if '"version": "0.170.0"' not in (three / 'node_modules/three/package.json').read_text():
        raise SystemExit('Install the pinned three@0.170.0 first.')
    server = ThreadingHTTPServer(('127.0.0.1', 0), type('H', (Handler,), {'three': three})); threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = play.chromium.launch(headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'])
    page = browser.new_page(viewport={'width': W, 'height': H}); page.set_default_timeout(180000); errors = []
    page.on('pageerror', lambda e: errors.append(str(e))); page.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'favicon' not in m.text and '404' not in m.text else None)
    base = f'http://127.0.0.1:{server.server_port}'
    page.goto(base + '/lightyears_kit.mjs')
    page.set_content(f'''<html><style>@font-face{{font-family:Anton;src:url({base}/fonts/Anton-Regular.ttf)}}@font-face{{font-family:NoteSans;font-weight:100 900;src:url({base}/sans/NotoSans.ttf)}}</style><body>
      <script type="importmap">{{"imports":{{"three":"{base}/three/build/three.module.js","three/addons/":"{base}/three/examples/jsm/"}}}}</script>
      <script>window.CUES={json.dumps(cues)}</script><script type="module" src="{base}/lightyears.mjs"></script></body></html>''')
    try:
        page.wait_for_function('window.sceneReady === true')
    except Exception as exc:
        raise RuntimeError('Scene did not start: ' + '; '.join(errors[:4])[:3000]) from exc
    if errors:
        raise RuntimeError('; '.join(errors[:4])[:3000])
    return browser, page, errors


def grab(page, t, fixed=False, q=0.95) -> bytes:
    return base64.b64decode(page.evaluate('([t,f,q])=>window.grab(t,f,q)', [t, fixed, q]).split(',')[1])


def _stills(work, three, jobs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, page, err = page_for(p, three, timeline(work)['cues'])
        for path, t, fixed in jobs: Path(path).write_bytes(grab(page, t, fixed))
        b.close()
        if err: raise RuntimeError('; '.join(err)[:3000])


def stills(work: Path, three: Path, only=None):
    """Nine numbered stage frames, plus fixed-camera pairs proving object motion without camera motion."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    tl, out = timeline(work), work / 'stills'; out.mkdir(exist_ok=True); jobs = []
    picks = [int(x) - 1 for x in only.split(',')] if only else range(9)
    for i in picks:
        a, b = tl['cues'][i], tl['cues'][i + 1]
        jobs += [(str(out / f'stage{i + 1}.jpg'), a + (b - a) * 0.72, False), (str(out / f'fixed{i + 1}a.jpg'), a + (b - a) * 0.25, True), (str(out / f'fixed{i + 1}b.jpg'), a + (b - a) * 0.8, True)]
    n = 2; ctx = get_context('spawn'); ps = [ctx.Process(target=_stills, args=(work, three, jobs[k::n])) for k in range(n)]
    [p.start() for p in ps]; [p.join() for p in ps]
    if any(p.exitcode for p in ps): raise SystemExit('Still render failed.')
    font = ImageFont.truetype(str(ROOT / 'assets/fonts/Anton-Regular.ttf'), 40); motion = {}
    for name, sets in (('stages_contact', [[f'stage{i + 1}'] for i in range(9)]), ('fixed_camera_pairs', [[f'fixed{i + 1}a', f'fixed{i + 1}b'] for i in range(9)])):
        files = [(i, f) for i, s in enumerate(sets) for f in s if (out / f'{f}.jpg').exists()]; cols = 5 if len(sets[0]) == 1 else 6; rows = math.ceil(len(files) / cols)
        sheet = Image.new('RGB', (cols * 360, rows * 640))
        for k, (i, f) in enumerate(files):
            im = Image.open(out / f'{f}.jpg').resize((360, 640)); d = ImageDraw.Draw(im); d.text((10, 4), str(i + 1), font=font, fill='#ffd75e', stroke_width=3, stroke_fill='black'); sheet.paste(im, (k % cols * 360, k // cols * 640))
        sheet.save(out / f'{name}.jpg', quality=90)
    for i in range(9):
        f = [out / f'fixed{i + 1}{x}.jpg' for x in 'ab']
        if all(x.exists() for x in f):
            a, b = (np.asarray(Image.open(x).convert('L'), float)[300:] for x in f); d = abs(a - b); motion[f'stage{i + 1}'] = {'mean_abs_diff': round(float(d.mean()), 2), 'pixels_changed_pct': round(float((d > 12).mean() * 100), 1)}
    (work / 'fixed_camera_motion.json').write_text(json.dumps(motion, indent=2)); print(json.dumps(motion))


def _frames(work, three, todo, deadline):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, page, err = page_for(p, three, timeline(work)['cues'])
        for f in todo:
            if time.time() > deadline: break
            path = work / 'frames' / f'{f:05d}.jpg'; tmp = path.with_suffix('.part'); tmp.write_bytes(grab(page, f / FPS)); tmp.rename(path)
        b.close()
        if err: raise RuntimeError('; '.join(err)[:3000])


def frames(work: Path, three: Path, budget: float, workers: int) -> bool:
    """Bounded and resumable: finished frames are kept, and the cache is dropped if the scene or timing changed."""
    tl, out = timeline(work), work / 'frames'
    key = hashlib.sha256(b''.join((HERE / f).read_bytes() for f in ('lightyears.mjs', 'lightyears_kit.mjs')) + json.dumps(tl['cues']).encode()).hexdigest(); mark = work / 'frames.key'
    if out.exists() and (not mark.exists() or mark.read_text() != key): shutil.rmtree(out)
    out.mkdir(exist_ok=True); mark.write_text(key); todo = [f for f in range(tl['frames']) if not (out / f'{f:05d}.jpg').exists()]; start = time.time()
    ctx = get_context('spawn'); ps = [ctx.Process(target=_frames, args=(work, three, todo[k::workers], start + budget)) for k in range(min(workers, len(todo)))]
    [p.start() for p in ps]; [p.join() for p in ps]; done = len(list(out.glob('*.jpg')))
    print(f'{done}/{tl["frames"]} frames, {time.time() - start:.0f}s'); return done == tl['frames'] and not any(p.exitcode for p in ps)


def finish(work: Path, output: Path):
    """Original synthesized pad and soft stage sounds: same recipe as channels/pipnpop/builds/make.py, used read-only."""
    sys.path.insert(0, str(ROOT))
    from channels.pipnpop.builds.make import captions, thuds
    tl = timeline(work); total = tl['total']; fonts = work / 'fonts'; fonts.mkdir(exist_ok=True); shutil.copy(ROOT / 'assets/fonts/Anton-Regular.ttf', fonts)
    captions([(r['start'], r['end'], r['text']) for r in tl['sentences']], total, work / 'captions.ass', W, H)  # every narrated word, existing style and safe area
    fx = thuds(tl['cues'], total, work / 'stage_sounds.wav')
    if len(list((work / 'frames').glob('*.jpg'))) != tl['frames']: raise SystemExit('Frames are incomplete.')
    pad = (f"aevalsrc='0.35*sin(2*PI*55*t)+0.22*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.05*t))+0.18*sin(2*PI*164.8*t)*(0.5+0.5*sin(2*PI*0.07*t+1))"
           f"+0.15*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.09*t+2))+0.05*sin(2*PI*440*t)*(0.5+0.5*sin(2*PI*0.31*t))':s=44100:d={total:.4f},"
           f"lowpass=f=1400,aecho=0.8:0.7:420|780:0.35|0.22,atrim=0:{total:.4f},afade=t=in:d=1.0,afade=t=out:st={total - 1.6:.3f}:d=1.6,volume=0.16[pad];"
           f"[1:a]apad=whole_dur={total:.4f},highpass=f=70,acompressor=threshold=0.12:ratio=3:attack=5:release=120,volume=1.15,asplit=2[nar][key];"
           f"[pad][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=450[duck];[2:a]apad=whole_dur={total:.4f},volume=0.32[fx];"
           f"[nar][duck][fx]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,alimiter=limit=0.84:level=0[a]")
    tmp = work / 'final.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', THREADS, '-framerate', str(FPS), '-i', str(work / 'frames/%05d.jpg'), '-i', str(work / 'voice/narration.wav'), '-i', str(fx), '-filter_complex_threads', THREADS,
                    '-filter_complex', f'[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,ass=captions.ass:fontsdir=fonts[v];{pad}', '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-threads', THREADS, '-preset', 'medium', '-crf', '17', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{total:.4f}', '-movflags', '+faststart', str(tmp)], check=True, cwd=work)
    output.parent.mkdir(parents=True, exist_ok=True); part = output.with_name(f'.{output.stem}.part'); shutil.copyfile(tmp, part); os.replace(part, output)  # atomic: readers never see a partial file
    sha = hashlib.sha256(output.read_bytes()).hexdigest(); (work / 'draft.json').write_text(json.dumps({'file': str(output), 'sha256': sha, 'approved': False, 'record': RECORD, 'narration_seconds': tl['narration_seconds'], 'seconds': total, 'frames': tl['frames'], 'width': W, 'height': H, 'fps': FPS, 'kokoro_speed': VOICE['kokoro_speed'], 'note': 'Unapproved test. Original procedural 3D and synthesized audio; no photos, paid media or uploads.'}, indent=2)); print(output, sha)



def qa(work: Path, video: Path, sheet: Path):
    """Numbered sheet of all nine stages taken from the finished captioned MP4, not from the browser."""
    from PIL import Image, ImageDraw, ImageFont
    tl = timeline(work); font = ImageFont.truetype(str(ROOT / 'assets/fonts/Anton-Regular.ttf'), 40); out = Image.new('RGB', (5 * 360, 2 * 640))
    for i in range(9):
        t = tl['cues'][i] + (tl['cues'][i + 1] - tl['cues'][i]) * 0.66
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-threads', THREADS, '-ss', f'{t:.3f}', '-i', str(video), '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], check=True, capture_output=True).stdout
        im = Image.open(io.BytesIO(raw)).convert('RGB'); im.save(sheet.with_name(f'{sheet.stem}-stage{i + 1}.png')); im = im.resize((360, 640)); ImageDraw.Draw(im).text((10, 4), str(i + 1), font=font, fill='#ffd75e', stroke_width=3, stroke_fill='black'); out.paste(im, (i % 5 * 360, i // 5 * 640))
    out.save(sheet, quality=92); print(sheet)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('step', choices=['voice', 'stills', 'frames', 'finish', 'qa'])
    ap.add_argument('--work', type=Path, default=Path('/mnt/documents/.lovable/makokogw-science-tests/lightyears')); ap.add_argument('--three', type=Path, default=HERE.parent, help='folder whose node_modules holds the pinned three@0.170.0 (default: procedural/)')
    ap.add_argument('--out', type=Path, default=Path('/mnt/documents/videos/MAKOKOGW-light-years-3D-test.mp4')); ap.add_argument('--budget', type=float, default=540); ap.add_argument('--workers', type=int, default=2); ap.add_argument('--only')
    a = ap.parse_args(); a.work.mkdir(parents=True, exist_ok=True)
    if a.step == 'voice': voice(a.work)
    elif a.step == 'stills': stills(a.work, a.three, a.only)
    elif a.step == 'frames': sys.exit(0 if frames(a.work, a.three, a.budget, a.workers) else 3)
    elif a.step == 'finish': finish(a.work, a.out)
    else: qa(a.work, a.out, Path('/tmp/lightyears-nine-stages.jpg'))
