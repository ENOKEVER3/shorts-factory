"""One picture per sentence, so viewers see what the narration is talking about.

Order of preference for every sentence:
1. Studio scene: content/scenes/<script_id>/scene_01.png ... made in the Illustration Studio.
2. Real NASA photo (public domain) when the scene plan says the sentence is about space/planets.
3. Gemini image of the planned scene (needs GEMINI_API_KEY with image quota; Google's free tier
   currently has none, so this switches itself off after one try unless billing is enabled).
4. Free stock photo (Pexels/Pixabay, only with their free keys) when the plan says one fits.
5. Pollinations.ai illustration of the planned scene (free, no key, ~1 image per 45 s).
6. Local procedural scene card (never fails).

The scene plan ("visuals"/"photos" on each script, or written by Gemini's free text tier at run
time) describes exactly what to show for each sentence - that is what makes pictures match.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import providers, gemini, quality, documentary
from .util import log, retry

STYLE = (
    "photorealistic 3D explanatory render, realistic materials and textures, physically based lighting, "
    "cinematic depth of field, documentary visualisation, highly detailed, sharp focus, "
    "no text, no words, no letters, no logos, no watermark"
)
# Per-channel look (config "visual_style"); the no-text guard is always appended.
NO_TEXT = "no text, no words, no letters, no logos, no watermark"
API = "https://image.pollinations.ai/prompt/"
FREE_GAP = 47  # free tier: 1 image every 45 s per IP
_last = [0.0]

# Pre-generated scenes from the Illustration Studio (content/scenes/<script_id>/scene_01.png ...).
SCENES_DIR = Path(__file__).resolve().parent.parent / "content" / "scenes"


def _pregenerated(script_id: str, index: int) -> Path | None:
    """Return the studio-made scene image for sentence `index`, if one was uploaded."""
    if not script_id:
        return None
    folder = SCENES_DIR / script_id
    for ext in ("png", "jpg", "jpeg", "webp"):
        candidate = folder / f"scene_{index + 1:02d}.{ext}"
        if candidate.exists():
            return candidate
    return None


def build_prompt(title: str, sentence: str, visual: str | None = None, style: str | None = None) -> str:
    subject = visual.strip() if visual else f"{sentence.strip()} (topic: {title.strip()})"
    look = f"{style.strip()}, {NO_TEXT}" if style and style.strip() else STYLE
    return f"{subject}. {look}"[:700]


def _valid_image(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 8000:
        return False
    try:
        from PIL import Image
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            return min(im.size) >= 256
    except Exception:  # noqa: BLE001
        return False


def _fetch(prompt: str, dst: Path, seed: int) -> Path:
    q = urllib.parse.urlencode({"width": 1024, "height": 1024, "nologo": "true", "seed": seed, "model": "flux"})
    url = API + urllib.parse.quote(prompt, safe="") + "?" + q
    wait = FREE_GAP - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": "shorts-factory/1.0"})
    try:
        _last[0] = time.time()
        with urllib.request.urlopen(req, timeout=120) as r:
            dst.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")
        m = re.search(r"Retry after (\d+)s", body)
        if m:  # wait exactly as long as the free tier asks before the next attempt
            _last[0] = time.time() - FREE_GAP + int(m.group(1)) + 2
        raise RuntimeError(f"HTTP {e.code}") from None
    if not _valid_image(dst):
        dst.unlink(missing_ok=True)
        raise RuntimeError("image service returned an invalid image")
    return dst


# --- Local fallback: procedural scene card (no network, always works) ---

CARD_PALETTES = [
    ("#050816", "#0e7490", "#22d3ee"), ("#0a0a0a", "#14532d", "#a3e635"),
    ("#0c0a09", "#7c2d12", "#fb923c"), ("#020617", "#1d4ed8", "#38bdf8"),
    ("#0b0f19", "#9f1239", "#f43f5e"), ("#04130f", "#0f766e", "#5eead4"),
]


def _rgb(h: str) -> tuple[int, int, int]:
    v = int(h.lstrip("#"), 16)
    return (v >> 16) & 255, (v >> 8) & 255, v & 255


def local_card(sentence: str, dst: Path, seed: int, size: int = 1024) -> Path:
    """Draw an abstract tech scene for one sentence. Deterministic per sentence text."""
    from PIL import Image, ImageDraw, ImageFilter

    rng = random.Random(int(hashlib.sha256(f"{sentence}|{seed}".encode()).hexdigest(), 16))
    deep, mid, glow = (_rgb(c) for c in CARD_PALETTES[seed % len(CARD_PALETTES)])
    img = Image.new("RGB", (size, size), deep)
    d = ImageDraw.Draw(img, "RGBA")

    for y in range(size):  # vertical gradient deep -> mid
        t = y / size
        d.line([(0, y), (size, y)], fill=tuple(int(deep[k] + (mid[k] - deep[k]) * t * 0.55) for k in range(3)))

    horizon = int(size * rng.uniform(0.62, 0.78))
    for i in range(14):  # perspective grid below the horizon
        y = horizon + int((size - horizon) * (i / 14) ** 1.7)
        d.line([(0, y), (size, y)], fill=glow + (max(10, 70 - i * 4),), width=2)
    vx = size // 2 + rng.randint(-size // 8, size // 8)
    for i in range(-9, 10):  # converging lines to a vanishing point
        d.line([(vx, horizon), (size // 2 + i * size // 6, size)], fill=glow + (26,), width=2)

    sun_r = rng.randint(size // 7, size // 5)  # glowing body on the horizon
    sx = vx + rng.randint(-size // 10, size // 10)
    halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([sx - sun_r * 2, horizon - sun_r * 2, sx + sun_r * 2, horizon + sun_r * 2], fill=glow + (60,))
    img.paste(Image.alpha_composite(img.convert("RGBA"), halo.filter(ImageFilter.GaussianBlur(sun_r))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([sx - sun_r, horizon - sun_r, sx + sun_r, horizon + sun_r], fill=glow + (235,))
    d.rectangle([0, horizon, size, size], fill=deep + (110,))  # sun sinks into the grid

    nodes = [(rng.randint(60, size - 60), rng.randint(60, horizon - 40)) for _ in range(rng.randint(7, 11))]
    for a in range(len(nodes)):  # constellation of linked nodes
        for b in range(a + 1, len(nodes)):
            if math.dist(nodes[a], nodes[b]) < size * 0.38:
                d.line([nodes[a], nodes[b]], fill=glow + (70,), width=2)
    for x, y in nodes:
        r = rng.randint(6, 14)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 230), outline=glow + (255,), width=3)

    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(dst, "JPEG", quality=90)
    return dst


# --- Scene plan: what to show for each sentence ---

PLAN_PROMPT = (
    "You are the picture editor for a YouTube Short. The narration is read one sentence at a time and ONE "
    "picture is shown while each sentence is spoken, so each picture must show exactly what that sentence is "
    "about, so a viewer who mutes the video can still follow the story.\n"
    "For EVERY sentence, in order, return an object:\n"
    '- "visual": 20-40 words. Name the concrete main subject of THIS sentence (resolve words like "it" or '
    '"this" using the earlier sentences), what it is doing, the setting, and the camera framing (close-up, '
    "wide shot, cross-section, cutaway). Prefer a realistic 3D explanatory model whenever it helps the viewer "
    "understand: cutaway cross-sections showing the inside, exploded views of parts, 3D reconstructions of "
    "places and routes, scale comparisons and step-by-step moments of the process being described. If the "
    "idea is abstract, show a clear physical 3D model or metaphor. One focal "
    "subject, centred, simple background. Keep the same main subject looking the same from picture to picture. "
    "Never ask for text, words, numbers, labels, charts, logos or user interfaces.\n"
    '- "photo": "nasa" when a real NASA photo would show it (planets, Earth from space, rockets, astronauts, the '
    'Moon, Mars), "stock" for an ordinary real-world object or place a stock photo site has, or "none" when '
    "only an illustration can show it (most future, hypothetical or microscopic ideas).\n"
    '- "query": 2-4 plain search words for that photo, or "" when photo is "none".\n'
    'Return ONLY JSON {"scenes": [...]} with exactly one item per sentence.'
)


def _gemini_plan(script: dict, cfg: dict | None) -> list[dict] | None:
    if not gemini.key():
        return None
    prompt = PLAN_PROMPT + "\n" + json.dumps({"title": script["title"], "sentences": script["sentences"]})
    try:
        scenes = retry(lambda: gemini.text_json(cfg, prompt)["scenes"], attempts=3, base_delay=8,
                       label="Gemini scene plan")
        if len(scenes) != len(script["sentences"]):
            raise ValueError("wrong number of scenes")
        return scenes
    except Exception as exc:  # noqa: BLE001 - planning is best-effort
        log(f"Scene plan from Gemini failed ({exc}); using sentence text for pictures")
        return None


def plan_to_fields(scenes: list[dict]) -> tuple[list[str | None], list[dict | None]]:
    visuals = [str(s.get("visual", "")).strip() or None for s in scenes]
    photos = [{"source": s.get("photo"), "query": str(s.get("query", "")).strip()}
              if s.get("photo") in ("nasa", "stock") and str(s.get("query", "")).strip() else None
              for s in scenes]
    return visuals, photos


def scene_plan(script: dict, cfg: dict | None = None) -> list[tuple[str | None, dict | None]]:
    """(visual description, photo search) for every sentence. Uses the plan stored in the script
    (written for the built-in bank), else asks Gemini's free tier if GEMINI_API_KEY is set."""
    n = len(script["sentences"])
    visuals, photos = script.get("visuals") or [], script.get("photos") or []
    if not visuals:
        scenes = _gemini_plan(script, cfg)
        if scenes:
            visuals, photos = plan_to_fields(scenes)
    return [(visuals[i] if i < len(visuals) else None, photos[i] if i < len(photos) else None) for i in range(n)]


# --- Free, licence-safe real photos ---
# NASA: public-domain space imagery, no key. Pexels / Pixabay: free licences (commercial use OK,
# no attribution required, we credit anyway), need a free API key as a GitHub secret.
# Never Google Images or Shutterstock results: those are copyrighted or paid.

UA = {"User-Agent": "shorts-factory/1.0 (+https://github.com)"}
PHOTO_CACHE = Path.home() / ".cache" / "shorts-factory" / "photos"
_PHOTO_STATE = threading.local()
_CACHE_LOCK = threading.Lock()


def _photo_timeout() -> float:
    left = getattr(_PHOTO_STATE, "deadline", time.monotonic() + 4) - time.monotonic()
    if left <= 0:
        raise TimeoutError("photo search budget exhausted")
    return min(4.0, left)


def _get_json(url: str, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=_photo_timeout()) as r:
        return json.loads(r.read())


def _nasa_retry(operation):
    """Retry transient NASA failures only, within the existing photo deadline."""
    deadline = getattr(_PHOTO_STATE, 'deadline', time.monotonic() + 12)
    for attempt in range(3):
        try:
            if time.monotonic() >= deadline:
                raise TimeoutError('photo search budget exhausted')
            return operation()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code not in (408, 429, 500, 502, 503, 504):
                raise
            delay = 0.25 * (2 ** attempt)
            if attempt == 2 or time.monotonic() + delay >= deadline:
                raise
            log(f'NASA request temporarily failed; retry {attempt + 2}/3')
            time.sleep(delay)


NASA_SKIP = re.compile(
    r"\b(?:logo|patch|insignia|poster|chart|graph|diagram|model|plot|spectrum|event|prize|ceremony|award|meeting|"
    r"briefing|conference|team|portrait|official|visit|students?|workshop|exhibit|signing|press|tour|"
    r"practice|training|finds|rhythm|virtual|mockup|testing|hearing|data|artist|illustration|concept|render)\b", re.I)
_STOP = {"in", "of", "the", "a", "an", "and", "on", "from", "with", "to", "at", "for"}


def _nasa(query: str) -> list[tuple[str, str]]:
    """Public-domain NASA images whose title matches the query; skips charts, events and logos."""
    PHOTO_CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(("subject-v4:" + query.casefold()).encode()).hexdigest()
    cached = PHOTO_CACHE / f"query-{key}.json"
    if cached.exists() and time.time() - cached.stat().st_mtime < 7 * 86400:
        try:
            return [tuple(x) for x in json.loads(cached.read_text())]
        except (ValueError, OSError):
            pass
    data = _nasa_retry(lambda: _get_json("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": query, "media_type": "image"})))
    words = [w for w in re.findall(r"[a-z]+", query.lower()) if w not in _STOP]
    scored = []
    for item in data["collection"]["items"][:40]:
        meta, links = item["data"][0], item.get("links") or []
        title = meta.get("title", "")
        text = (title + " " + " ".join(meta.get("keywords") or [])).lower()
        if not links or NASA_SKIP.search(title + " " + " ".join(meta.get("keywords") or [])):
            continue
        hits = sum(1 for w in words if re.search(r"\b" + re.escape(w) + r"\b", text))
        # Require the concrete subject, not a loose match on 'space', 'impact' or 'blue'.
        subject = next((w for w in words if w not in {"blue", "marble", "space", "impact", "surface", "rotation"}), "")
        if hits == 0 or (subject and not re.search(r"\b" + re.escape(subject) + r"\b", text)):
            continue
        entities = set(words) & {"earth", "mars", "moon", "sun", "asteroid", "crater", "bennu", "didymos", "voyager", "jupiter", "saturn"}
        if any(not re.search(r"\b" + re.escape(entity) + r"\b", text) for entity in entities):
            continue
        if "meteor crater" in query.lower() and re.search(r"\bmars\b|\bmoon\b", text):
            continue
        href = links[0]["href"].replace("~thumb", "~medium").replace("~small", "~medium")
        scored.append((hits, href, f"\"{title[:80]}\" - NASA (public domain)"))
    scored.sort(key=lambda x: -x[0])
    results = [(h, c) for _n, h, c in scored]
    if results:
        with _CACHE_LOCK:
            cached.write_text(json.dumps(results))
    return results


def _pexels(query: str) -> list[tuple[str, str]]:
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    portrait = getattr(_PHOTO_STATE, 'documentary', False)
    data = _get_json("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
        {"query": query, "per_page": 10, "orientation": "portrait" if portrait else "square"}), {"Authorization": key})
    return [(p["src"].get("large2x", p["src"]["large"]) if portrait else p["src"]["large"],
             f"Photo by {p['photographer']} on Pexels") for p in data.get("photos", [])
            if _candidate_matches(query, p.get('alt', ''))]


def _pixabay(query: str) -> list[tuple[str, str]]:
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    data = _get_json("https://pixabay.com/api/?" + urllib.parse.urlencode(
        {"key": key, "q": query, "image_type": "photo", "safesearch": "true", "per_page": 10}))
    return [(h["largeImageURL"], f"Image by {h['user']} on Pixabay") for h in data.get("hits", [])
            if _candidate_matches(query, h.get('tags', ''))]


def _unsplash(query: str) -> list[tuple[str, str]]:
    key = os.environ.get("UNSPLASH_ACCESS_KEY")
    if not key:
        return []
    data = _get_json("https://api.unsplash.com/search/photos?" + urllib.parse.urlencode(
        {"query": query, "per_page": 10, "content_filter": "high"}), {"Authorization": f"Client-ID {key}"})
    out = []
    for p in data.get("results", []):
        text = ' '.join([p.get('alt_description') or '', p.get('description') or '',
                         ' '.join(t.get('title', '') for t in p.get('tags', []))])
        if not _candidate_matches(query, text):
            continue
        try:  # Unsplash API rule: report each photo we use as a download
            _get_json(p["links"]["download_location"], {"Authorization": f"Client-ID {key}"})
        except Exception:  # noqa: BLE001
            pass
        out.append((p["urls"]["regular"], f"Photo by {p['user']['name']} on Unsplash"))
        if len(out) >= 3:
            break
    return out


def _candidate_matches(query: str, description: str) -> bool:
    """Uriel rejects unlabelled/unrelated stock results; other profiles stay unchanged.

    Metadata matching is a conservative filter, not proof of historical authenticity.
    """
    if not getattr(_PHOTO_STATE, 'strict_subject', False):
        return True
    stop = {'a', 'an', 'the', 'of', 'in', 'on', 'at', 'and', 'with', 'photo', 'photograph'}
    def terms(text):
        return {w.rstrip('s') for w in re.findall(r'[a-z0-9]+', text.lower()) if w not in stop}
    wanted = terms(query)
    return bool(wanted) and wanted.issubset(terms(description))


def _size_links(url: str) -> list[str]:
    """NASA publishes no 'medium' size for some pictures; the same picture is then tried larger."""
    if "images-assets.nasa.gov" not in url or "~medium." not in url:
        return [url]
    return [url, url.replace("~medium.", "~large."), url.replace("~medium.", "~orig.")]


def find_photo(photo: dict, dst: Path, used: set[str]) -> str | None:
    """Download the best free photo for this sentence. Returns the credit line, or None."""
    sources = [_nasa] if photo.get("source") == "nasa" else []
    if photo.get("source") != "nasa":
        sources += [_pexels, _unsplash, _pixabay]
    # Same-subject alternates (Uriel plans only) run after every source misses the precise query.
    for query, source in [(q, s) for q in [photo["query"], *photo.get("alternates", [])] for s in sources]:
        try:
            results = source(query)
        except Exception as exc:  # noqa: BLE001
            log(f"Photo search {source.__name__} failed ({exc})")
            continue
        for url, credit in results[:2]:
            if url in used:
                continue  # never show the same photo twice in one video
            try:
                PHOTO_CACHE.mkdir(parents=True, exist_ok=True)
                cached = PHOTO_CACHE / (hashlib.sha256(url.encode()).hexdigest() + ".jpg")
                if cached.exists() and _valid_image(cached):
                    shutil.copyfile(cached, dst)
                else:
                    for link in _size_links(url):
                        try:
                            def download():
                                with urllib.request.urlopen(urllib.request.Request(link, headers=UA), timeout=_photo_timeout()) as r:
                                    return r.read(20_000_000)
                            dst.write_bytes(_nasa_retry(download) if photo.get('source') == 'nasa' else download())
                        except urllib.error.HTTPError:
                            continue  # this size was never published; try the next one
                        if _valid_image(dst):
                            with _CACHE_LOCK:
                                shutil.copyfile(dst, cached)
                            break
            except Exception:  # noqa: BLE001
                continue
            if _valid_image(dst):
                if getattr(_PHOTO_STATE, 'documentary', False) and not quality.check_image(dst)[0]:
                    dst.unlink(missing_ok=True)
                    continue  # try the next subject-matched photo instead of accepting a blurry first result
                used.add(url)
                return credit
            dst.unlink(missing_ok=True)
    return None


def matching_photo(sentence: str, visual: str | None, photo: dict | None, title: str) -> dict | None:
    """Resolve explicit sentence subjects before contextual/pronoun scene plans.

    Impact is shown as a real impact crater, never an invented photograph of a hypothetical event.
    Specific missions/places keep their written plans; no unrelated generic Earth fallback.
    """
    text = sentence.lower()
    if re.search(r"\bearth\b", text) and re.search(r"rotat|spin|axis", text):
        return {"source": "nasa", "query": "earth blue marble"}
    if re.search(r"asteroid|meteor", text) and re.search(r"impact|hit|struck|crash|crater", text):
        return {"source": "nasa", "query": "meteor crater"}
    if photo and photo.get("query"):
        if photo.get('source') == 'nasa' and photo['query'].casefold() == 'black hole dark':
            resolved = dict(photo)
            resolved['query'] = 'black hole'
            return resolved
        return dict(photo)
    context = (visual or sentence or title).lower()
    for subject in ("bennu", "didymos", "voyager", "mars", "jupiter", "saturn", "asteroid", "moon", "earth", "sun"):
        if re.search(r"\b" + subject + r"\b", context):
            return {"source": "nasa", "query": "earth blue marble" if subject == "earth" else subject}
    return None


def _real_photos(script: dict, plan: list, work: Path, cfg: dict) -> list[Path | None]:
    """Four parallel, cached searches; no AI calls or card creation in real-only mode."""
    started = time.monotonic()
    deadline = started + min(float(cfg.get("picture_budget_seconds", 20)), 20)
    strict = cfg.get('channel_name') == 'Uriel.'
    if strict:
        from channels.uriel.visual_plan import resolve
        plan = resolve(script, plan)
    requests = [dict(p) if strict and p and p.get('query') else matching_photo(s, v, p, script["title"])
                for s, (v, p) in zip(script["sentences"], plan)]

    # Profiles that enable `stock_video` in their own config: moving footage first, inside its own
    # budget, so a slow clip never starves the photo fallback. Long videos keep their photo plan.
    clips: dict[int, tuple] = {}
    stock = {} if script.get('chapters') else cfg.get('stock_video') or {}
    if stock.get('enabled'):
        from channels.uriel import stock_video as footage
        auto_clip = footage.auto_clip
        sharp = stock.get('quality') == 'high'
        options = {} if strict else {
            'min_size': footage.SHARP if sharp else footage.STANDARD,
            'min_seconds': float(stock.get('min_seconds', 0)), 'note': 'illustrative'}
        label = "illustrative stock video (not case evidence)" if strict else "illustrative stock video"
        wanted, repeats = [], {}
        for i, photo in enumerate(requests):
            clip = footage.reviewed_clip(script, i) if strict else None
            if clip:
                clips[i] = (clip[0], "reviewed illustrative stock video (not case evidence)", clip[1])
            elif stock.get('auto') and photo and photo.get('query') and photo.get('source', 'stock') in ('stock', 'pexels', 'pixabay'):
                queries = [photo['query'], *photo.get('alternates', [])]
                repeats[photo['query']] = repeats.get(photo['query'], -1) + 1
                wanted.append((i, queries, repeats[photo['query']]))
        if wanted:
            clip_deadline = time.monotonic() + min(float(stock.get('budget_seconds', 90)), 180)
            with ThreadPoolExecutor(max_workers=4) as pool:
                found = list(pool.map(lambda w: auto_clip(w[1], w[2], clip_deadline, **options), wanted))
            shown = set()
            for (i, _q, _n), clip in zip(wanted, found):
                if clip and not strict and clip[0] in shown:
                    continue  # never replay the same footage for a second sentence
                if clip:
                    shown.add(clip[0])
                    clips[i] = (clip[0], label, clip[1])
            log(f"Moving footage matched for {len(clips)} of {len(requests)} scenes; the rest use matched photos")
        deadline = time.monotonic() + min(float(cfg.get("picture_budget_seconds", 20)), 20)

    def fetch(item):
        i, photo = item
        _PHOTO_STATE.deadline = deadline
        _PHOTO_STATE.documentary = documentary.enabled(cfg)
        _PHOTO_STATE.strict_subject = strict
        if i in clips:
            return clips[i]
        studio = _pregenerated(script.get("id", ""), i)
        if studio and _valid_image(studio):
            return studio, "studio scene (still, animated)", None
        dst = work / f"img_{i:02d}.jpg"
        credit = find_photo(photo, dst, set()) if photo else None
        return (dst, "licensed photo (still, animated)", credit) if credit else (None, "unavailable", None)

    # Pool identical queries: one search/download for repeated sentences about the same subject.
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs, futures = {}, []
        for i, photo in enumerate(requests):
            studio = _pregenerated(script.get("id", ""), i)
            key = ("scene", i) if studio or i in clips else json.dumps(photo, sort_keys=True)
            if key not in jobs:
                jobs[key] = pool.submit(fetch, (i, photo))
            futures.append(jobs[key])
        results = [job.result() for job in futures]
    out, sources, credits, seen, accepted = [], [], [], [], {}
    for i, (path, source, credit) in enumerate(results):
        is_clip = path and Path(path).suffix.lower() == '.mp4'
        if path and (is_clip or quality.check_image(path, seen)[0]):
            out.append(path)
            sources.append(source)
            if credit:
                credits.append(credit)
            if not is_clip:
                accepted[json.dumps(requests[i], sort_keys=True)] = path
        elif requests[i] and json.dumps(requests[i], sort_keys=True) in accepted:
            # Hold only the same physical subject; Earth must never explain a missing asteroid.
            out.append(accepted[json.dumps(requests[i], sort_keys=True)])
            sources.append("matching real picture held")
        else:
            out.append(None)
            sources.append("pending")
    # A missed search holds the nearest real photo from this Short (never a drawn card).
    real = [k for k, x in enumerate(out) if x is not None]
    if not real:
        raise RuntimeError("No matching real photo for any scene; Short held, never replaced with a drawn card.")
    require_match = strict or (cfg.get('channel_name') == 'MAKOKOGW' and script.get('require_matched_scenes') is True)
    if require_match and len(real) != len(out):
        missing = ', '.join(str(i + 1) for i, path in enumerate(out) if path is None)
        script['_photo_queries'] = requests
        name = 'Uriel' if strict else cfg.get('channel_name')
        raise RuntimeError(f"{name} scenes {missing} have no matching photo; held instead of showing unrelated imagery")
    for k, x in enumerate(out):
        if x is None:
            near = min(real, key=lambda r: (abs(r - k), r > k))
            out[k] = out[near]
            sources[k] = "nearest real picture held"
    script["_sources"], script["_credits"] = sources, list(dict.fromkeys(credits))
    script["_photo_queries"] = requests
    script["_photo_seconds"] = round(time.monotonic() - started, 2)
    log(f"Real photos ready in {script['_photo_seconds']}s (parallel searches + persistent cache)")
    return out


def _gemini_image(prompt: str, dst: Path, cfg: dict | None) -> Path:
    dst.write_bytes(gemini.image(cfg, prompt))
    if not _valid_image(dst):
        dst.unlink(missing_ok=True)
        raise RuntimeError("Gemini returned an invalid image")
    return dst


def _accept(path: Path, seen: list[int], label: str) -> bool:
    ok, why = quality.check_image(path, seen)
    if not ok:
        log(f"{label} rejected by quality check: {why}; trying the next source")
        path.unlink(missing_ok=True)
    return ok


def illustrate(script: dict, work: Path, seed_base: int, cfg: dict | None = None, started: float = 0.0) -> list[Path | None]:
    """Return one image path (or None on failure) per sentence. Order of preference:
    studio scene -> real free photo (when the plan says a photo fits) -> AI illustration of the
    planned scene -> local scene card. Photo credits are stored in script["_credits"]."""
    # In real-only mode never spend minutes asking an AI planner for missing scene plans.
    if (cfg or {}).get("real_images_only"):
        n = len(script["sentences"])
        vs, ps = script.get("visuals") or [], script.get("photos") or []
        plan = [(vs[i] if i < len(vs) else None, ps[i] if i < len(ps) else None) for i in range(n)]
        return _real_photos(script, plan, work, cfg or {})
    plan = scene_plan(script, cfg)
    out: list[Path | None] = []
    credits: list[str] = []
    used: set[str] = set()
    seen: list[int] = []
    ok = local = pre = photos = gem = 0
    budget = providers.Budget(cfg, script.get("id", ""))
    # Time box: the free picture service allows one image every ~45 s, so a long script could
    # otherwise stall the queue. After the budget, remaining scenes use instant local cards.
    pic_secs = float((cfg or {}).get("picture_budget_seconds", 60))
    t0 = started or time.time()
    no_more_pics = False
    sources: list[str] = []
    real_only = bool((cfg or {}).get("real_images_only", False))
    use_gemini = bool(gemini.key()) and (cfg or {}).get("gemini_images", True) and budget.allow("gemini_image")
    for i, sentence in enumerate(script["sentences"]):
        visual, photo = plan[i]
        dst = work / f"img_{i:02d}.jpg"
        studio = _pregenerated(script.get("id", ""), i)
        if studio and _valid_image(studio) and quality.check_image(studio, seen, min_side=256)[0]:
            out.append(studio)
            sources.append("studio scene (still, animated)")
            pre += 1
            continue
        if photo and photo.get("source") == "nasa" and photo.get("query"):
            credit = find_photo(photo, dst, used)  # a real NASA photo beats any drawing of space
            if credit and _accept(dst, seen, f"Photo {i + 1}"):
                out.append(dst)
                credits.append(credit)
                sources.append("licensed photo (still, animated)")
                photos += 1
                continue
        prompt = build_prompt(script["title"], sentence, visual, (cfg or {}).get("visual_style"))
        if no_more_pics or (time.time() - t0) > pic_secs:
            no_more_pics = True
            try:
                out.append(local_card(sentence, dst, seed_base + i))
                sources.append("motion graphic card")
                local += 1
            except Exception as exc2:  # noqa: BLE001
                log(f"Illustration {i + 1} skipped: {exc2}")
                out.append(None)
                sources.append("none")
            continue
        if use_gemini:
            try:
                _gemini_image(prompt, dst, cfg)
                budget.record("gemini_image")
                use_gemini = budget.allow("gemini_image")
                if _accept(dst, seen, f"Gemini image {i + 1}"):
                    out.append(dst)
                    sources.append("AI image (still, animated)")
                    gem += 1
                    continue
            except gemini.QuotaBlocked as exc:
                use_gemini = False  # no image quota on this key: do not waste time on every sentence
                log(f"Gemini images unavailable ({exc}); using free illustrations instead")
            except Exception as exc:  # noqa: BLE001
                log(f"Gemini image {i + 1} failed ({exc}); trying the next picture source")
        if photo and photo.get("source") == "stock" and photo.get("query"):
            credit = find_photo(photo, dst, used)
            if credit and _accept(dst, seen, f"Photo {i + 1}"):
                out.append(dst)
                credits.append(credit)
                sources.append("licensed photo (still, animated)")
                photos += 1
                continue
        try:
            retry(lambda: _fetch(prompt, dst, seed_base + i),
                  attempts=3, base_delay=1, label=f"Illustration {i + 1}")
            if not _accept(dst, seen, f"Illustration {i + 1}"):
                raise RuntimeError("failed quality check")
            out.append(dst)
            sources.append("free AI illustration (still, animated)")
            ok += 1
        except Exception as exc:  # noqa: BLE001 - the online service is best-effort only
            log(f"Illustration {i + 1} online failed ({exc}); drawing local scene card")
            try:
                out.append(local_card(sentence, dst, seed_base + i))
                sources.append("motion graphic card")
                local += 1
            except Exception as exc2:  # noqa: BLE001 - visuals are optional, never block a post
                log(f"Illustration {i + 1} skipped: {exc2}")
                out.append(None)
                sources.append("none")
    if real_only:
        # Never show drawn cards: swap each for another real NASA photo, or let the previous real
        # picture stay on screen longer. Cards stay only if no real picture exists at all.
        for i, src in enumerate(sources):
            if src != "motion graphic card":
                continue
            visual, photo = plan[i]
            dst = work / f"real_{i:02d}.jpg"
            q = (photo or {}).get("query") or script.get("photo_query") or script["title"]
            credit = None
            if time.time() - t0 < pic_secs + 30:
                try:
                    credit = find_photo({"source": "nasa", "query": q}, dst, used)
                except Exception:  # noqa: BLE001
                    credit = None
            if credit and _accept(dst, seen, f"Real photo {i + 1}"):
                out[i] = dst
                credits.append(credit)
                sources[i] = "licensed photo (still, animated)"
            elif any(x == "licensed photo (still, animated)" or "image" in x or "studio" in x or "illustration" in x
                     for x in sources):
                out[i] = None
                sources[i] = "previous real picture held"
        if out and out[0] is None:
            first = next((k for k, x in enumerate(out) if x is not None), None)
            if first is not None:
                out[0] = out[first]
    script["_sources"] = sources
    script["_credits"] = list(dict.fromkeys(credits))
    log(f"Pictures: {pre} studio scenes, {photos} real photos, {gem} Gemini images, {ok} free AI illustrations, "
        f"{local} local cards "
        f"(scene plan: {'yes' if any(v for v, _ in plan) else 'no'})")
    return out


def segments(images: list[Path | None], timeline: list[tuple[float, float, str]], total: float):
    """Merge per-sentence images into (path, start, end); a failed image extends the previous one."""
    segs: list[list] = []
    for img, (start, _end, _s) in zip(images, timeline):
        if img is not None:
            if segs:
                segs[-1][2] = start
            segs.append([img, start, total])
    return [(p, s, e) for p, s, e in segs if e - s > 0.3]
