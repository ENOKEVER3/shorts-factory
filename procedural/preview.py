"""Contact sheet for checking a scene before a full render: frames late in each stage, default cues.

Usage: python3 procedural/preview.py 0.85 scene_a.mjs scene_b.mjs   (sheets go to /tmp/prev)
Not a posting dependency; never uploads.
"""
import asyncio
import sys
import threading
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from procedural.render import QuietHandler, ROOT  # noqa: E402

OUT = Path('/tmp/prev')


async def main(scenes, frac):
    from PIL import Image
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        for scene in scenes:
            page = await b.new_page(viewport={'width': 360, 'height': 640})
            errs = []
            page.on('pageerror', lambda e: errs.append(str(e)))
            await page.goto(f'http://127.0.0.1:{server.server_port}/')
            await page.set_content('<html><body><script>window.CUES=[]</script><script type="module" src="/' + scene + '"></script></body></html>')
            try:
                await page.wait_for_function('window.sceneReady === true', timeout=60000)
            except Exception:  # noqa: BLE001
                print(scene, 'FAILED', errs[:6])
                await page.close()
                continue
            cues = await page.evaluate('window.stageCues')
            shots = []
            for n in range(len(cues) - 1):
                for f in frac:
                    await page.evaluate('(t)=>window.renderFrame(t)', cues[n] + f * (cues[n + 1] - cues[n]))
                    path = OUT / f'{scene}-{n}-{f}.png'
                    await page.locator('canvas').screenshot(path=str(path), timeout=120000)
                    shots.append(path)
            cols = 4
            rows = -(-len(shots) // cols)
            sheet = Image.new('RGB', (cols * 270, rows * 480), 'black')
            for i, s in enumerate(shots):
                sheet.paste(Image.open(s).resize((270, 480)), ((i % cols) * 270, (i // cols) * 480))
            sheet.save(OUT / f'{scene}.jpg', quality=82)
            print(scene, 'ok', errs[:6])
            await page.close()
        await b.close()
    server.shutdown()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[2:], [float(x) for x in sys.argv[1].split(',')]))
