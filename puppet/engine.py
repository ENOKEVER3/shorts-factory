"""Free code-driven 2D puppet engine for Pip & Pop.

Layered characters (body, head, eyes, mouths, arms, tail) drawn in code, then
animated per frame: lip-sync from each voice line's loudness, random blinks,
eyes that look at whoever speaks, body bobs, waves/hugs/hops, a gentle camera
push-in on the speaker, falling snow and twinkling tree lights. No GPU, no
paid service: PIL + numpy + FFmpeg, so it runs on GitHub Actions.

usage: python engine.py WORK_DIR OUT.mp4 [MUSIC.wav]   (WORK_DIR from voices.py)
       python engine.py WORK_DIR --frames 2 8 12        (preview stills)
"""
import json, math, random, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SS = 1080, 1920, 30, 3
INK = (74, 40, 30, 255)
HERE = Path(__file__).parent
random.seed(7)

def sprite(w, h, fn):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    q = lambda b: [v * SS for v in b]; qp = lambda pts: [(x * SS, y * SS) for x, y in pts]
    class P:
        def e(s, b, f, o=INK, lw=4): d.ellipse(q(b), fill=f, outline=o, width=int(lw * SS) if o else 0)
        def p(s, pts, f, o=INK, lw=4):
            d.polygon(qp(pts), fill=f)
            if o: d.line(qp(pts + pts[:1]), fill=o, width=int(lw * SS), joint="curve")
        def r(s, b, rad, f, o=INK, lw=4): d.rounded_rectangle(q(b), rad * SS, fill=f, outline=o, width=int(lw * SS) if o else 0)
        def a(s, b, st, en, o=INK, lw=4): d.arc(q(b), st, en, fill=o, width=int(lw * SS))
        def l(s, pts, o=INK, lw=4): d.line(qp(pts), fill=o, width=int(lw * SS), joint="curve")
    fn(P())
    return im.resize((w, h), Image.LANCZOS)

def star_pts(cx, cy, R, r, n=5, rot=-90):
    return [(cx + (R if i % 2 == 0 else r) * math.cos(math.radians(rot + i * 180 / n)),
             cy + (R if i % 2 == 0 else r) * math.sin(math.radians(rot + i * 180 / n))) for i in range(n * 2)]

def eyes_set(rx, ry, lash=False):
    w, h = int(rx * 2 + 24), int(ry * 2 + 24); cx, cy = w / 2, h / 2; out = {}
    for look in (-1, 0, 1):
        def f(P, look=look):
            P.e([cx - rx, cy - ry, cx + rx, cy + ry], (255, 255, 255, 255), lw=3)
            px = cx + look * rx * 0.35
            P.e([px - rx * .62, cy - ry * .55, px + rx * .62, cy + ry * .75], (40, 24, 20, 255), o=None)
            P.e([px - rx * .3, cy - ry * .4, px + rx * .02, cy - ry * .05], (255, 255, 255, 255), o=None)
            if lash: P.l([(cx + rx * .6, cy - ry * .85), (cx + rx * 1.0, cy - ry * 1.1)], lw=4)
        out[look] = sprite(w, h, f)
    out["closed"] = sprite(w, h, lambda P: P.a([cx - rx, cy - ry * .6, cx + rx, cy + ry * .9], 200, 340, lw=5))
    return out

def mouths(wd):
    w, h = int(wd * 1.6), int(wd * 1.3); cx, cy = w / 2, h * .38
    out = [sprite(w, h, lambda P: P.a([cx - wd * .45, cy - wd * .35, cx + wd * .45, cy + wd * .2], 20, 160, lw=5))]
    for k in (0.28, 0.5, 0.75):
        def f(P, k=k):
            ow, oh = wd * (0.55 + k * .35), wd * k
            P.p([(cx - ow / 2, cy), (cx + ow / 2, cy), (cx + ow * .3, cy + oh), (cx - ow * .3, cy + oh)], (150, 45, 50, 255), lw=4)
            P.e([cx - ow * .25, cy + oh * .45, cx + ow * .25, cy + oh * .95], (240, 120, 120, 255), o=None)
            P.r([cx - ow * .38, cy + 1, cx + ow * .38, cy + oh * .22], 3, (255, 255, 255, 255), o=None)
        out.append(sprite(w, h, f))
    return out

class Char:
    def __init__(s, x, ground): s.x, s.ground = x, ground; s.blink_next = random.uniform(1, 3); s.blink_t = -1
    def blink(s, t):
        if t > s.blink_next and s.blink_t < 0: s.blink_t = t
        if s.blink_t >= 0 and t - s.blink_t > 0.14: s.blink_t = -1; s.blink_next = t + random.uniform(2.0, 4.2)
        return s.blink_t >= 0

def paste_rot(dst, im, cx, cy, ang):
    if abs(ang) > 0.05: im = im.rotate(ang, resample=Image.BICUBIC)
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

SKIN, CREAM = (249, 201, 160, 255), (252, 240, 220, 255)
def build_pip():
    S = {}; hair = (226, 86, 42, 255); teal = (127, 209, 185, 255)
    def head(P):
        P.p([(60, 230), (40, 150), (95, 70), (150, 40), (215, 25), (290, 45), (345, 95), (375, 170), (365, 260), (330, 330), (90, 330)], hair)
        P.e([300, 215, 345, 270], SKIN, lw=3); P.e([75, 215, 120, 270], SKIN, lw=3)
        P.e([95, 105, 325, 340], SKIN)
        P.p([(85, 175), (110, 95), (170, 70), (250, 68), (310, 100), (335, 170), (290, 130), (250, 150), (200, 120), (160, 150), (120, 140)], hair)
        for x, y in [(140, 265), (152, 275), (128, 278), (270, 265), (282, 277), (258, 278)]: P.e([x - 3, y - 3, x + 3, y + 3], (215, 120, 80, 255), o=None)
        P.e([118, 268, 158, 292], (250, 150, 140, 160), o=None); P.e([262, 268, 302, 292], (250, 150, 140, 160), o=None)
        P.p([(95, 95), (60, 70), (65, 120)], teal, lw=3); P.p([(95, 95), (130, 70), (125, 120)], teal, lw=3); P.e([86, 85, 104, 105], teal, lw=3)
    S["head"] = sprite(420, 420, head)
    def body(P):
        P.r([150, 380, 185, 470], 12, (110, 70, 50, 255)); P.r([215, 380, 250, 470], 12, (110, 70, 50, 255))
        P.r([135, 455, 195, 490], 16, (180, 60, 50, 255)); P.r([205, 455, 265, 490], 16, (180, 60, 50, 255))
        P.r([120, 60, 280, 250], 60, CREAM); P.r([130, 170, 270, 400], 40, (47, 143, 138, 255))
        P.r([145, 60, 172, 200], 10, (47, 143, 138, 255)); P.r([228, 60, 255, 200], 10, (47, 143, 138, 255))
        P.e([148, 175, 170, 197], (245, 196, 66, 255), lw=3); P.e([230, 175, 252, 197], (245, 196, 66, 255), lw=3)
        P.r([170, 230, 230, 290], 10, (60, 160, 154, 255), lw=3)
        P.r([95, 75, 135, 240], 20, CREAM); P.e([92, 225, 135, 265], SKIN, lw=3)
    S["body"] = sprite(400, 500, body)
    S["arm"] = sprite(300, 460, lambda P: (P.r([130, 230, 170, 380], 20, CREAM), P.e([127, 365, 173, 408d, SKIN, lw=3)))
    S["eyes"] = eyes_set(30, 36, lash=True); S["mouth"] = mouths(56); return S

def build_barnaby():
    S = {}; B, L = (91, 143, 214, 255), (190, 215, 245, 255)
    def head(P):
        P.e([40, 40, 140, 140], B); P.e([65, 65, 115, 115], L, lw=3); P.e([300, 40, 400, 140], B); P.e([325, 65, 375, 115], L, lw=3)
        P.e([50, 70, 390, 400], B, lw=5); P.e([140, 240, 300, 370], L); P.e([195, 245, 245, 280], (50, 35, 45, 255), lw=3)
        P.e([95, 270, 140, 300], (240, 150, 170, 150), o=None); P.e([300, 270, 345, 300], (240, 150, 170, 150), o=None)
    S["head"] = sprite(440, 440, head)
    S["body"] = sprite(480, 580, lambda P: (P.e([60, 40, 420, 520], B, lw=5), P.e([140, 150, 340, 480], L), P.e([90, 470, 210, 560], B, lw=5), P.e([270, 470, 390, 560], B, lw=5)))
    S["arm"] = sprite(320, 560, lambda P: (P.r([115, 280, 205, 500], 45, B, lw=5), P.e([110, 450, 210, 530], (190, 215, 245, 255), lw=4)))
    S["eyes"] = eyes_set(24, 28); S["mouth"] = mouths(58); return S

def build_flick():
    S = {}; O, C, D = (240, 130, 45, 255), (255, 240, 225, 255), (60, 40, 40, 255)
    def head(P):
        P.p([(70, 120), (60, 20), (140, 85)], O); P.p([(290, 120), (300, 20), (220, 85)], O)
        P.p([(75, 105), (72, 50), (115, 90)], D, o=None); P.p([(285, 105), (288, 50), (245, 90)], D, o=None)
        P.e([50, 70, 310, 310], O); P.p([(90, 230), (180, 300), (270, 230), (240, 300), (180, 320), (120, 300)], C, lw=3)
        P.e([168, 228, 192, 248], (50, 35, 45, 255), o=None)
    S["head"] = sprite(360, 360, head)
    S["body"] = sprite(360, 320, lambda P: (P.e([100, 40, 260, 260], O), P.e([135, 90, 225, 250], C, lw=3), P.r([120, 230, 160, 300], 16, D), P.r([200, 230, 240, 300], 16, D)))
    S["tail"] = sprite(360, 360, lambda P: (P.p([(180, 180), (250, 120), (320, 30), (345, 90), (330, 160), (260, 200)], O), P.p([(320, 30), (345, 90), (325, 75), (305, 45)], C, lw=3)))
    S["eyes"] = eyes_set(22, 26); S["mouth"] = mouths(42); return S

def build_pop():
    S = {}; g = Image.new("RGBA", (420, 420)); ImageDraw.Draw(g).ellipse([60, 60, 360, 360], fill=(255, 230, 120, 130))
    S["glow"] = g.filter(ImageFilter.GaussianBlur(40))
    S["body"] = sprite(300, 300, lambda P: (P.p(star_pts(150, 160, 135, 62), (255, 214, 60, 255), lw=6), P.e([75, 165, 110, 190], (245, 130, 100, 170), o=None), P.e([190, 165, 225, 190], (245, 130, 100, 170), o=None)))
    S["eyes"] = eyes_set(16, 20); S["mouth"] = mouths(34); return S

def background():
    top, mid, bot = np.array([40, 44, 110.]), np.array([120, 80, 160.]), np.array([250, 170, 150.])
    k = np.arange(H)[:, None] / 1300
    col = np.where(k < .62, top + (mid - top) * np.minimum(k * 1.6, 1), mid + (bot - mid) * np.clip((k - .62) / .38, 0, 1))
    arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = np.clip(col, 0, 255)[:, None, :]; arr[..., 3] = 255
    bg = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(bg)
    for _ in range(90):
        x, y, r = random.randint(0, W), random.randint(0, 900), random.choice([1, 1, 2, 3]); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, 255))
    d.ellipse([780, 180, 940, 340], fill=(255, 248, 215, 255))
    bg.alpha_composite(sprite(W, H, lambda P: (P.e([-400, 1150, 700, 1900], (210, 225, 245, 255), o=(150, 170, 210, 255)), P.e([350, 1100, 1500, 1950], (225, 235, 250, 255), o=(150, 170, 210, 255)), P.r([-20, 1440, W + 20, H + 20], 0, (240, 246, 255, 255), o=None))))
    def tree(P):
        P.r([135, 520, 165, 600], 4, (110, 70, 50, 255))
        for w2, y2 in [(130, 520), (110, 400), (85, 280)]: P.p([(150, y2 - 200), (150 + w2, y2), (150 - w2, y2)], (40, 120, 80, 255))
        P.p(star_pts(150, 80, 32, 14), (255, 214, 60, 255), lw=3)
    bg.alpha_composite(sprite(300, 620, tree), (690, 440)); return bg

def load_lines(work):
    lines = json.load(open(Path(work) / "lines.json")); t = 0.7
    for ln in lines:
        ln["start"] = t
        with wave.open(ln["wav"]) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        hop = 44100 // FPS
        env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)])
        ln["env"] = np.clip(env / (env.max() * 0.6 + 1e-6), 0, 1); t += ln["dur"] + 0.45
    return lines, t

class Scene:
    def __init__(s, lines, end):
        s.lines, s.dur = lines, 30.0; s.end_card = max(end - 0.25, s.dur - 4.0)
        s.bg = background()
        s.lights = [(840 + random.uniform(-1, 1) * (40 + (y - 120) * .22), 440 + y, random.choice([(255, 90, 90), (255, 220, 80), (120, 220, 255), (150, 255, 150)]), random.uniform(0, 6)) for y in range(150, 520, 28) for _ in range(2)]
        s.snow = [[random.uniform(0, W), random.uniform(0, H), random.uniform(2, 6), random.uniform(40, 110), random.uniform(0, 6)] for _ in range(140)]
        s.PIP, s.BAR, s.FLI, s.POP = build_pip(), build_barnaby(), build_flick(), build_pop()
        s.c = {"barnaby": Char(230, 1560), "pip": Char(560, 1600), "flick": Char(880, 1640), "pop": Char(430, 560)}
        fp = HERE / "Baloo2.ttf"
        s.font = ImageFont.truetype(str(fp), 64); s.font.set_variation_by_name("ExtraBold")
        s.big = ImageFont.truetype(str(fp), 120); s.big.set_variation_by_name("ExtraBold")

    def level(s, name, tt):
        lvl = 0.0
        for ln in s.lines:
            if ln["char"] in (name, "all"):
                i = int((tt - ln["start"]) * FPS)
                if 0 <= i < len(ln["env"]): lvl = max(lvl, ln["env"][i])
        return lvl
    def speaker(s, tt):
        return next((ln for ln in s.lines if ln["start"] - 0.2 <= tt <= ln["start"] + ln["dur"] + 0.2), None)
    def look(s, me, sp):
        if not sp or sp["char"] not in s.c: return 0
        sx = s.c[sp["char"]].x; return 0 if abs(sx - me) < 30 else (1 if sx > me else -1)
    def face(s, head, S, eyes, mpos, ch, tt, look, lvl):
        h = head.copy(); es = S["eyes"]["closed"] if ch.blink(tt) else S["eyes"][look]
        for ex, ey in eyes: h.alpha_composite(es, (int(ex - es.width / 2), int(ey - es.height / 2)))
        m = S["mouth"][0 if lvl < .12 else 1 if lvl < .4 else 2 if lvl < .7 else 3]
        h.alpha_composite(m, (int(mpos[0] - m.width / 2), int(mpos[1] - m.height * .38))); return h

    def frame(s, fi):
        tt = fi / FPS; im = s.bg.copy(); d = ImageDraw.Draw(im); sp = s.speaker(tt)
        talking = lambda n: bool(sp) and sp["char"] in (name, "all")
        for x, y, col, ph in s.lights:
            b = .45 + .55 * (0.5 + 0.5 * math.sin(tt * 4 + ph)); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(*[int(v * b) for v in col], 255))
        # Barnaby: breathing, opens arms into a hug while talking
        c = s.c["barnaby"]; lvl = s.level("barnaby", tt); B = s.BAR
        by = c.ground - 290 + math.sin(tt * 2.2) * 6 + lvl * 10
        hug = (math.sin(tt * 5) * .5 + .5) if sp and sp["char"] == "barnaby" else 0
        paste_rot(im, B["arm"], c.x - 150, by - 140, -15 - hug * 70 + math.sin(tt * 2) * 4)
        paste_rot(im, B["arm"], c.x + 150, by - 140, 15 + hug * 70 - math.sin(tt * 2) * 4)
        im.alpha_composite(B["body"], (int(c.x - 240), int(by - 290)))
        paste_rot(im, s.face(B["head"], B, [(165, 200), (275, 200)], (220, 315), c, tt, s.look(c.x, sp), lvl), c.x, by - 380, math.sin(tt * 1.4) * 4 + (math.sin(tt * 7) * 3 if talking("barnaby") else 0))
        # Pip: bounces and waves while talking
        c = s.c["pip"]; lvl = s.level("pip", tt); P = s.PIP; tk = talking("pip")
        by = c.ground - 250 - abs(math.sin(tt * 3)) * (14 if tk else 5)
        paste_rot(im, P["arm"], c.x + 85, by - 165, (150 + math.sin(tt * 9) * 25) if tk else 8 + math.sin(tt * 1.5) * 5)
        im.alpha_composite(P["body"], (int(c.x - 200), int(by - 250)))
        paste_rot(im, s.face(P["head"], P, [(165, 225), (255, 225)], (210, 300), c, tt, s.look(c.x, sp), lvl), c.x, by - 330, math.sin(tt * 1.7) * 5 + (math.sin(tt * 6) * 4 if tk else 0))
        # Flick: hyper hops and tail wag
        c = s.c["flick"]; lvl = s.level("flick", tt); F = s.FLI; tk = talking("flick")
        cx = c.x + (math.sin(tt * 6) * 25 if tk else 0); by = c.ground - 160 - abs(math.sin(tt * (8 if tk else 2.5))) * (40 if tk else 8)
        paste_rot(im, F["tail"], cx + 50, by + 30, math.sin(tt * (10 if tk else 3)) * 18)
        im.alpha_composite(F["body"], (int(cx - 180), int(by - 160)))
        paste_rot(im, s.face(F["head"], F, [(140, 175), (220, 175)], (180, 262), c, tt, s.look(c.x, sp), lvl), cx, by - 210, math.sin(tt * 2.3) * 6 + (math.sin(tt * 8) * 6 if tk else 0))
        # Pop: floats, glows, squashes as it talks
        c = s.c["pop"]; lvl = s.level("pop", tt); O = s.POP
        cx = c.x + math.sin(tt * 1.3) * 40; cy = c.ground + math.sin(tt * 2.6) * 30 - lvl * 20
        im.alpha_composite(O["glow"], (int(cx - 210), int(cy - 210)))
        st = s.face(O["body"], O, [(118, 150), (182, 150)], (150, 195), c, tt, s.look(c.x, sp), lvl)
        sc = 1 + lvl * .08; st = st.resize((int(300 * sc), int(300 * (2 - sc))), Image.BICUBIC)
        paste_rot(im, st, cx, cy, math.sin(tt * 2) * 10 + (math.sin(tt * 9) * 6 if talking("pop") else 0))
        for sn in s.snow:
            y = (sn[1] + tt * sn[3]) % H; x = sn[0] + math.sin(tt + sn[4]) * 20
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, 255))
        if sp and sp["char"] in s.c:  # camera push-in on the speaker
            k = min(1, max(0, (pt - sp["start"] + .2) / .6)) * min(1, max(0, (sp["start"] + sp["dur"] + .2 - tt) / .4))
            z = 1 + .07 * k; ch = s.c[sp["char"]]
            fx = W / 2 + (ch.x - W / 2) * .5 * k;
            fy = H / 2 + (min(ch.ground, 1500) - 300 - H / 2) * .4 * k
            if z > 1.001:
                cw, chh = W / z, H / z; x0 = min(max(fx - cw / 2, 0), W - cw); y0 = min(max(fy - chh / 2, 0), H - chh)
                im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + chh))
        d = ImageDraw.Draw(im)
        if sp and tt >= sp["start"] and tt < s.end_card:
            rows = [""]
            for wd in sp["text"].split():
                if d.textlength(rows[-1] + " " + wd, font=s.font) > 900: rows.append(wd)
                else: rows[-1] = (rows[-1] + " " + wd).strip()
            y = 1700 - 40 * len(rows)
            for in rows:
                d.text(((W - d.textlength(r, font=s.font)) / 2, y), r, font=s.font, fill=(255, 255, 255), stroke_width=8, stroke_fill=(60, 30, 80)); y += 78
        if tt >= s.end_card:
            a = min(1, (tt - s.end_card) / .5); ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
            od.rounded_rectangle([90, 230, 990, 640], 50, fill=(255, 255, 255, int(235 * a)), outline=(140, 70, 200, int(255 * a)), width=10)
            for txt, f, y, col in [("PIP & POP!", s.big, 260, (226, 86, 42)), ("Episode 1: The Lost Star", s.font, 420, (60, 30, 80)), ("Full episode on our channel!", s.font, 510, (140, 70, 200))]:
                od.text(((W - od.textlength(txt, font=f)) / 2, y), txt, font=f, fill=(*col, int(255 * a)))
            im.alpha_composite(ov)
        return im.convert("RGB")

def render(work, out, music=None):
    lines, end = load_lines(work); sc = Scene(lines, end); work = Path(work)
    inputs, filt = [], []
    for i, ln in enumerate(lines):
        inputs += ["-i", ln["wav"]]; filt.append(f"[{i}]adelay={int(ln['start'] * 1000)}:all=1,volume=1.6[v{i}]")
    n = len(lines); mix = "".join(f"[v{i}]" for i in range(n))
    if music:
        inputs += ["-i", str(music)]; filt.append(f"[{n}]volume=0.18,afade=t=out:st={sc.dur - 2}:d=2[m]"); mix += "[m]"; n += 1
    filt.append(f"{mix}amix=inputs={n}:normalize=0,loudnorm=I=-15:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[a]", "-t", str(sc.dur), "-ar", "44100", str(work / "mix.wav")], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(work / "mix.wav"),
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], stdin=subprocess.PIPE)
    for fi in range(int(sc.dur * FPS)): p.stdin.write(sc.frame(fi).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit("ffmpeg failed")

if __name__ == "__main__":
    work = sys.argv[1]
    if sys.argv[2] == "--frames":
        lines, end = load_lines(work); sc = Scene(lines, end)
        for t in sys.argv[3:]: sc.frame(int(float(t) * FPS)).save(Path(work) / f"f_{t}.png")
    else:
        render(work, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
