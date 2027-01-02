"""Isolated 3D science test: 'Why tardigrades can survive in space' (e-036-tardigrades).

Steps (each resumable, run in the foreground):
  voice   measured Kokoro am_adam narration through src/tts.py at speed 1.0
  stills  one inspection frame per scene plus fixed-camera motion pairs
  frames  deterministic Three.js frames; existing frames are skipped, so re-run to resume
  mux     labels + disclosure, narration, original synth bed, final MP4
  check   ffprobe facts, full decode and loudness of the final MP4

Never uploads, never approves, never touches channels, queues or scheduled rendering.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time

os.environ.setdefault('OMP_NUM_THREADS', '3')  # keep the shared machine usable
HERE = Path(__file__).resolve().parent
PROCEDURAL = HERE.parent
FACTORY = PROCEDURAL.parent
sys.path.insert(0, str(FACTORY))

SCENE = 'tardigrades.mjs'
SCRIPT_ID = 'e-036-tardigrades'
VOICE = {'kokoro': True, 'kokoro_voice': 'am_adam', 'kokoro_speed': 1.0,
         'edge_voice': 'en-US-ChristopherNeural', 'edge_rate': '+0%', 'piper_voice': 'en_US-ryan-high'}
FREE_ONLY = {'providers': {'enabled_paid': [], 'daily_limit_usd': 0, 'monthly_limit_usd': 0, 'max_paid_calls_per_video': 0}}
LABELS = ['WATER BEAR', '10 DAYS IN SPACE', 'PROTECTIVE TUN', 'CELL PROTECTION', 'EXTREME CONDITIONS',
          'ADD WATER', 'NOT IMMORTAL', 'CONTROLLED EXPERIMENT', 'LIFE IN MOSS']
DISCLOSURE = '3D scientific illustration • not to scale'
TAIL_SECONDS = 1.2  # same closing beat as channels/pipnpop/builds/make.py
WIDTH, HEIGHT, FPS = 720, 1280, 24


def bank_sentences(path: Path = FACTORY / 'content' / 'scripts_flagship.json') -> list[str]:
    data = json.loads(path.read_text(encoding='utf-8'))
    rows = data if isinstance(data, list) else data.get('scripts', [])
    return next(row for row in rows if row.get('id') == SCRIPT_ID)['sentences']


def sentences() -> list[str]:
    """Nine narration lines: the bank text plus the documented sourced addition, for this test only."""
    return json.loads((HERE / 'tardigrades_narration.json').read_text(encoding='utf-8'))['sentences']


def timing(work: Path) -> dict:
    return json.loads((work / 'timeline.json').read_text())


def voice(work: Path) -> None:
    from src import tts
    lines = sentences()
    narration, timeline, engine = tts.synthesize(lines, work / 'voice', VOICE, FREE_ONLY)
    if engine != 'kokoro':
        raise SystemExit(f'Expected the Kokoro voice, got {engine}; not rendering a substitute voice.')
    spoken, total = timeline[-1][1], round(timeline[-1][1] + TAIL_SECONDS, 2)
    data = {'script_id': SCRIPT_ID, 'engine': engine, 'voice': VOICE['kokoro_voice'], 'speed': VOICE['kokoro_speed'],
            'narration': str(narration), 'narration_seconds': round(spoken, 3), 'total_seconds': total,
            'cues': [round(a, 3) for a, _, _ in timeline] + [total],
            'lines': [{'start': round(a, 3), 'end': round(b, 3), 'text': s} for a, b, s in timeline]}
    (work / 'timeline.json').write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps({k: data[k] for k in ('engine', 'narration_seconds', 'total_seconds', 'cues')}, indent=2))


def three_dir() -> Path:
    """Pinned three 0.170.0: procedural/node_modules, or THREE_DEP=<folder with node_modules>."""
    for base in (os.environ.get('THREE_DEP'), str(PROCEDURAL)):
        if base and (Path(base) / 'node_modules/three/build/three.module.js').exists():
            found = Path(base) / 'node_modules'
            version = json.loads((found / 'three/package.json').read_text())['version']
            if version != json.loads((PROCEDURAL / 'package.json').read_text())['dependencies']['three']:
                raise SystemExit(f'three {version} does not match the pinned version.')
            return found
    raise SystemExit('Install the pinned dependency: bun install --frozen-lockfile in procedural/, or set THREE_DEP.')


class Handler(SimpleHTTPRequestHandler):
    modules: Path

    def translate_path(self, path):
        clean = path.split('?')[0]
        if clean.startswith('/node_modules/'):
            return str(self.modules / clean.removeprefix('/node_modules/'))
        return super().translate_path(path)

    def do_GET(self):
        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return
        super().do_GET()

    def log_message(self, *args):
        pass


def frame_dir(work: Path, root: Path) -> Path:
    key = hashlib.sha256((HERE / SCENE).read_bytes() + json.dumps(timing(work)['cues']).encode()).hexdigest()[:12]
    return root / key


async def capture(work: Path, jobs: list[tuple[float, bool, Path]], workers: int, seconds: float) -> dict:
    """Render (time, fixed_camera, path) jobs until done or the time budget ends."""
    from playwright.async_api import async_playwright
    Handler.modules = three_dir()
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(HERE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    todo = [job for job in jobs if not job[2].exists()]
    started, errors, info, done = time.perf_counter(), [], {}, 0
    cues = timing(work)['cues']
    try:
        async with async_playwright() as p:
            async def worker(index: int):
                nonlocal done
                mine = todo[index * len(todo) // workers:(index + 1) * len(todo) // workers]
                if not mine:
                    return
                browser = await p.chromium.launch(headless=True,
                                                  args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'])
                page = await browser.new_page(viewport={'width': WIDTH, 'height': HEIGHT})
                page.set_default_timeout(180000)
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
                await page.goto(f'http://127.0.0.1:{server.server_port}/{SCENE}')
                await page.set_content('<html><body style="margin:0;background:#000"><script>window.CUES=' + json.dumps(cues) +
                                       f'</script><script type="module" src="/{SCENE}"></script></body></html>')
                await page.wait_for_function('window.sceneReady === true')
                for t, fixed, path in mine:
                    if time.perf_counter() - started > seconds or errors:
                        break
                    data = await page.evaluate('([t,f])=>{window.renderFrame(t,f);return document.querySelector("canvas").toDataURL("image/jpeg",0.96)}', [t, fixed])
                    temp = path.with_suffix('.part')
                    temp.write_bytes(base64.b64decode(data.split(',')[1]))
                    temp.rename(path)
                    done += 1
                info['renderer'] = await page.evaluate('''()=>{const g=document.querySelector('canvas').getContext('webgl2'),
                  e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'unknown'}''')
                await browser.close()
            await asyncio.gather(*(worker(i) for i in range(workers)))
    finally:
        server.shutdown()
        server.server_close()
    if errors:
        raise SystemExit('Browser scene errors: ' + '; '.join(errors[:5]))
    return {'rendered': done, 'remaining': len(todo) - done, 'elapsed_seconds': round(time.perf_counter() - started, 1), **info}


def stage_times(cues: list[float], fraction: float) -> list[float]:
    return [a + (b - a) * fraction for a, b in zip(cues, cues[1:])]


def stills(work: Path, workers: int, seconds: float) -> None:
    """Scene stills, and two frames per scene with the camera frozen to prove subject motion."""
    out = Path('/tmp/tardigrade-stills')
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    cues = timing(work)['cues']
    jobs = [(t, False, out / f'scene{i + 1}-{name}.jpg') for name, f in (('a', .22), ('b', .55), ('c', .92))
            for i, t in enumerate(stage_times(cues, f))]
    jobs += [(t, True, out / f'fixed{i + 1}-{name}.jpg') for name, f in (('a', .62), ('b', .92)) for i, t in enumerate(stage_times(cues, f))]
    jobs.sort(key=lambda job: job[0])
    print(json.dumps(asyncio.run(capture(work, jobs, workers, seconds))))


def frames(work: Path, root: Path, workers: int, seconds: float) -> None:
    out = frame_dir(work, root)
    out.mkdir(parents=True, exist_ok=True)
    count = round(timing(work)['total_seconds'] * FPS)
    result = asyncio.run(capture(work, [(i / FPS, False, out / f'{i:05}.jpg') for i in range(count)], workers, seconds))
    log = work / 'render-log.jsonl'
    with log.open('a') as handle:
        handle.write(json.dumps({'frames_key': out.name, 'workers': workers, **result}) + '\n')
    print(json.dumps({**result, 'frames': count, 'dir': str(out)}))


def stamp(t: float) -> str:
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02}:{t % 60:05.2f}'


def fitted(text: str, size: int = 66, width: int = 560) -> int:
    """Largest Anton size, up to `size`, whose measured width stays clear of the right-hand interface."""
    from PIL import ImageFont
    font = ImageFont.truetype(str(FACTORY / 'assets' / 'fonts' / 'Anton-Regular.ttf'), size)
    return min(size, int(size * width / (font.getlength(text) + len(text))))


def labels(cues: list[float], out: Path) -> Path:
    """Exact approved labels, left aligned under the persistent disclosure, clear of the Shorts interface."""
    head = (f'[Script Info]\nScriptType: v4.00+\nPlayResX: {WIDTH}\nPlayResY: {HEIGHT}\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, '
            'ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
            'Style: Label,Anton,66,&H00F2F8FF,&H00F2F8FF,&H64100804,&H96000000,0,0,0,0,100,100,1,0,1,2,2,7,0,0,0,1\n'
            'Style: Note,Noto Sans,22,&H10E6EEF4,&H00FFFFFF,&H50100804,&H96000000,0,0,0,0,100,100,0.3,0,1,1.4,1,7,0,0,0,1\n'
            'Style: Bar,Anton,20,&H0055B4FF,&H0055B4FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n\n'
            '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    total = cues[-1]
    rows = [f'Dialogue: 0,{stamp(0)},{stamp(total)},Note,,0,0,0,,{{\\pos(64,134)}}{DISCLOSURE}',
            f'Dialogue: 0,{stamp(0)},{stamp(total)},Bar,,0,0,0,,{{\\pos(46,138)\\p1}}m 0 0 l 5 0 l 5 116 l 0 116']
    for text, a, b in zip(LABELS, cues, cues[1:]):
        fade = '' if a == 0 else '\\fad(160,120)'
        rows.append(f'Dialogue: 1,{stamp(a)},{stamp(b)},Label,,0,0,0,,{{\\pos(62,162)\\fs{fitted(text)}{fade}}}{text}')
    out.write_text(head + '\n'.join(rows) + '\n', encoding='utf-8')
    return out


def audio_graph(total: float) -> str:
    """Pad, ducking and loudness chain reproduced from channels/pipnpop/builds/make.py, without its build thuds."""
    return (
        f"aevalsrc='0.35*sin(2*PI*55*t)+0.22*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.05*t))+0.18*sin(2*PI*164.8*t)*(0.5+0.5*sin(2*PI*0.07*t+1))"
        f"+0.15*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.09*t+2))+0.05*sin(2*PI*440*t)*(0.5+0.5*sin(2*PI*0.31*t))':s=44100:d={total:.2f},"
        f"lowpass=f=1400,aecho=0.8:0.7:420|780:0.35|0.22,afade=t=in:d=1.5,afade=t=out:st={max(total - 2, 0):.2f}:d=2,volume=0.16[pad];"
        f"[1:a]apad=whole_dur={total:.2f},highpass=f=70,acompressor=threshold=0.12:ratio=3:attack=5:release=120,volume=1.15,asplit=2[nar][key];"
        f"[pad][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=450[duck];"
        f"[nar][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84:level=disabled[a]")


def mux(work: Path, root: Path, out: Path) -> None:
    data = timing(work)
    source, total = frame_dir(work, root), data['total_seconds']
    count = round(total * FPS)
    missing = [i for i in range(count) if not (source / f'{i:05}.jpg').exists()]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing; run the frames step again to resume.')
    ass = labels(data['cues'], work / 'labels.ass')
    from channels.pipnpop.builds.make import captions  # shared spoken-caption contract
    spoken = captions([(x['start'], x['end'], x['text']) for x in data['lines']], total, work / 'captions.ass', WIDTH, HEIGHT)
    fonts = f"fontsdir={FACTORY / 'assets' / 'fonts'}"
    video = (f"[0:v]format=gbrp,split[base][g];[g]scale=iw/4:ih/4,curves=all='0/0 0.62/0 1/1',gblur=sigma=7,scale={WIDTH}:{HEIGHT}[glow];"
             f"[base][glow]blend=all_mode=screen:all_opacity=0.55,vignette=angle=PI/5.2,noise=alls=3:allf=t,format=yuv420p,"
             f"ass={ass.name}:{fonts},ass={spoken.name}:{fonts}[v];")
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = work / 'mux.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', str(source / '%05d.jpg'), '-i', data['narration'],
                    '-filter_complex', video + audio_graph(total), '-map', '[v]', '-map', '[a]', '-frames:v', str(count), '-filter_complex_threads', '2',
                    '-c:v', 'libx264', '-threads', '2', '-preset', 'medium', '-crf', '17', '-r', str(FPS), '-color_range', 'tv',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{count / FPS:.4f}', '-movflags', '+faststart', str(temp)],
                   check=True, cwd=work)
    shutil.move(temp, out)
    print(out)


def check(work: Path, out: Path) -> dict:
    facts = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'format=duration,size:stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,sample_rate,channels,duration,pix_fmt',
        '-of', 'json', str(out)]))
    decode = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(out), '-f', 'null', '-'], capture_output=True, text=True)
    loud = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(out), '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    summary = loud[loud.rfind('Summary:'):]
    pick = lambda key: next((line.split(':')[1].strip() for line in summary.splitlines() if line.strip().startswith(key)), None)
    data = timing(work)
    report = {'file': str(out), 'sha256': hashlib.sha256(out.read_bytes()).hexdigest(), 'approved': False, 'ffprobe': facts,
              'full_decode_errors': decode.stderr.strip() or 'none', 'integrated_loudness': pick('I:'), 'true_peak': pick('Peak:'),
              'narration_seconds': data['narration_seconds'], 'total_seconds': data['total_seconds'], 'cues': data['cues'],
              'labels': LABELS, 'disclosure': DISCLOSURE, 'rights': 'Original procedural geometry, animation and synth bed; Three.js MIT; Kokoro open voice model.'}
    (work / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('step', choices=['voice', 'stills', 'frames', 'mux', 'check'])
    parser.add_argument('--work', type=Path, required=True, help='narration, stills, labels and report')
    parser.add_argument('--frames-dir', type=Path, default=Path('/tmp/tardigrade-frames'))
    parser.add_argument('--out', type=Path, help='final MP4 (mux and check)')
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--seconds', type=float, default=540, help='stop after this many seconds; re-run to resume')
    args = parser.parse_args()
    args.work = args.work.resolve()
    args.work.mkdir(parents=True, exist_ok=True)
    if args.step in ('mux', 'check') and not args.out:
        parser.error('--out is required')
    {'voice': lambda: voice(args.work), 'stills': lambda: stills(args.work, args.workers, args.seconds),
     'frames': lambda: frames(args.work, args.frames_dir, args.workers, args.seconds),
     'mux': lambda: mux(args.work, args.frames_dir, args.out), 'check': lambda: check(args.work, args.out)}[args.step]()
