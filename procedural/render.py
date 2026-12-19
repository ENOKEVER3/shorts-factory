"""Optional deterministic Three.js frame capture; not a posting dependency."""
from __future__ import annotations
import argparse
import asyncio
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parent


def settings(width=540, height=960, fps=24, seconds=15):
    """15 s greenhouse; other scenes may run 10-30 s; narrated build reels up to 58 s."""
    if width < 1 or height < 1 or width % 2 or height % 2 or width * 16 != height * 9:
        raise ValueError('Use positive even 9:16 dimensions.')
    if not 24 <= fps <= 60 or not 10 <= seconds <= 58:
        raise ValueError('Build samples run 10–58 seconds at 24–60 fps.')
    return {'width': width, 'height': height, 'fps': fps, 'seconds': seconds, 'frames': round(fps*seconds)}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


async def render(output: Path, cfg: dict, preview_dir: Path | None = None, scene: str = 'scene.mjs',
                 cues: list[float] | None = None):
    """`cues` are stage start times in seconds, taken from measured narration by the reel maker."""
    from playwright.async_api import async_playwright
    if not (ROOT / 'node_modules/three/build/three.module.js').exists():
        raise RuntimeError('Install this isolated folder’s pinned dependency first (bun install or npm install).')
    output.parent.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    errors=[]
    try:
        with tempfile.TemporaryDirectory(prefix='procedural-frames-') as tmp:
            directory=Path(tmp)
            previews = preview_dir if preview_dir is not None else directory
            previews.mkdir(parents=True, exist_ok=True)
            async with async_playwright() as p:
                browser=await p.chromium.launch(headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                page=await browser.new_page(viewport={'width':cfg['width'],'height':cfg['height']})
                page.set_default_timeout(180000)  # software rendering can be slow when several reels render at once
                page.on('pageerror', lambda e: errors.append(str(e)))
                await page.goto(f'http://127.0.0.1:{server.server_port}/')
                await page.set_content('<html><body><script>window.CUES='+json.dumps(cues or [])+'</script>'
                    '<script type="module" src="/'+scene+'"></script></body></html>')
                await page.wait_for_function('window.sceneReady === true')
                canvas=page.locator('canvas')
                # Verify actual assembly motion with a fixed camera, independently of the orbit.
                for t in (2,cfg['seconds']/2,cfg['seconds']-1) if preview_dir is not None else ():
                    await page.evaluate('(t)=>window.renderFrame(t,true)',t)
                    await canvas.screenshot(path=str(previews / f'{output.stem}-frame-{int(t)}.png'))
                for frame in range(cfg['frames']):
                    await page.evaluate('(t)=>window.renderFrame(t)',frame/cfg['fps'])
                    await canvas.screenshot(path=str(directory/f'{frame:04}.png'))
                gpu=await page.evaluate('''() => { const g=document.querySelector('canvas').getContext('webgl2');
                  const e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'unknown'; }''')
                await browser.close()
            if errors:
                raise RuntimeError('Browser scene errors: '+ '; '.join(errors))
            subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(cfg['fps']),'-i',str(directory/'%04d.png'),
                '-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p',
                '-movflags','+faststart',str(output)],check=True)
        metrics={**cfg,'elapsed_seconds':round(time.perf_counter()-started,2),'renderer':gpu,
          'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'approved':False,
          'audio':'none','rights':'Original procedural geometry and animation; Three.js MIT dependency.',
          'purpose':'Visual-style draft, not a structural engineering design or a production-approved cutaway.'}
        output.with_suffix('.json').write_text(json.dumps(metrics,indent=2)+'\n')
        print(json.dumps(metrics,indent=2))
    finally:
        server.shutdown();server.server_close()


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--width',type=int,default=540)
    parser.add_argument('--height',type=int,default=960)
    parser.add_argument('--fps',type=int,default=24)
    parser.add_argument('--preview-dir',type=Path)
    parser.add_argument('--seconds',type=float,default=15)
    parser.add_argument('--scene',default='scene.mjs')
    args=parser.parse_args()
    asyncio.run(render(args.out,settings(args.width,args.height,args.fps,args.seconds),args.preview_dir,args.scene))