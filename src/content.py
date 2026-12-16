"""Where scripts come from.

1. content/scripts_survival.json - everyday survival stories (roads, vehicles, lifts), posted first
   content/scripts_flagship.json - Earth, space and natural body mysteries
   content/scripts_peril.json   - bodily-limits / physical-peril 4-beat batch
   content/scripts_next.json    - the refined next batch: search-phrased titles, hook in sentence one
   content/scripts_founders.json - tech founder rise/fall/comeback stories
   content/scripts_curiosity.json - high-intent curiosity questions, used first
   content/scripts_space.json - cinematic space
   content/scripts_v3.json - curiosity science/AI explainers, used first
   content/scripts_v2.json - simple AI explainers
   content/scripts.json    - original future-tech scripts
2. content/generated/    - scripts written by Gemini's free tier once the bank runs out (optional)

Only scripts whose "theme" is listed in config "themes" are posted (AI in technology, the planet,
biology, future technology). Allowed scripts are rotated by theme so the two Shorts of a day are
about different subjects.
"""
from __future__ import annotations

import json
import re
import random

from . import gemini
from .util import BASE, PROFILE, ROOT, load_json, log, retry, save_json

BANK_PERIL = ROOT / "content" / "scripts_peril.json"
BANK_SURVIVAL = ROOT / "content" / "scripts_survival.json"
BANK_FLAGSHIP = ROOT / "content" / "scripts_flagship.json"
# Batches whose final line is the payoff or safety step: narration is measured and never trimmed.
COMPLETE_STORY_BATCHES = {"earth-mysteries-50", "everyday-survival"}
BANK_NEXT = ROOT / "content" / "scripts_next.json"
BANK_SPACE = ROOT / "content" / "scripts_space.json"
BANK_FOUNDERS = ROOT / "content" / "scripts_founders.json"
BANK_CURIOSITY = ROOT / "content" / "scripts_curiosity.json"
BANK_V3 = ROOT / "content" / "scripts_v3.json"
BANK_V2 = ROOT / "content" / "scripts_v2.json"
BANK = ROOT / "content" / "scripts.json"
GENERATED = (BASE / "generated") if PROFILE else ROOT / "content" / "generated"

THEME_TEXT = {
    "ai": "AI in technology (how AI systems work, what they can and cannot do, real AI uses)",
    "space": "space and planets (the Sun, every planet, eclipses, asteroid impacts, NASA missions and space exploration history), told cinematically",
    "planet": "the planet (Earth, the Moon, Mars and other planets, climate, oceans, natural forces)",
    "biology": "biology (the human body, DNA, medicine, animals, life)",
    "curiosity": "high-intent curiosity (forbidden or inaccessible places, what-happens-if science, hidden infrastructure, everyday engineering, human body limits), answered accurately with a clear payoff",
    "con-artist": "documented con artists and impostors, how the deception worked and how it was exposed",
    "escape": "documented escapes, heists and big frauds, the trick behind them and how it was exposed",
    "case-mystery": "documented unsolved or overturned cases, told with only verified facts",
    "founders": "documented tech founder rise, fall and comeback stories (startups, inventors, Silicon Valley), with verified numbers and dates",
    "future-tech": "future technology (energy, robots, rockets, materials, computing, inventions)",
}


def _valid(s: dict) -> bool:
    return (
        isinstance(s.get("title"), str)
        and 10 <= len(s["title"]) <= 90
        and isinstance(s.get("sentences"), list)
        and 5 <= len(s["sentences"]) <= 11
        and all(isinstance(x, str) and 3 <= len(x) <= 220 for x in s["sentences"])
        and 60 <= len(" ".join(s["sentences"]).split()) <= 160  # about 55 seconds of narration
    )


def all_scripts() -> list[dict]:
    if PROFILE:  # a second channel only uses its own bank, never the main channel's topics
        scripts = list(load_json(BASE / "scripts.json", []))
        for p in sorted(GENERATED.glob("*.json")):
            scripts.append(load_json(p))
        return scripts
    scripts = list(load_json(BANK_SURVIVAL, [])) + list(load_json(BANK_FLAGSHIP, [])) + list(load_json(BANK_PERIL, [])) + list(load_json(BANK_NEXT, [])) + list(load_json(BANK_FOUNDERS, [])) + list(load_json(BANK_CURIOSITY, [])) + list(load_json(BANK_SPACE, [])) + list(load_json(BANK_V3, [])) + list(load_json(BANK_V2, [])) + list(load_json(BANK, []))
    for p in sorted(GENERATED.glob("*.json")):
        scripts.append(load_json(p))
    return scripts


CURIOSITY_THEMES = {"biology", "planet", "space", "curiosity"}
CURIOSITY_TITLE = re.compile(r"^(why|what happens|what would|what if)\b", re.I)
# Owner-rejected speculative "What if we could/built/sent…" thought experiments stay banked but never queue.
SPECULATIVE_TITLE = re.compile(r"^what (?:if|would happen if) (we (could|built|sent|tried)\b|fusion power)", re.I)
ABSTRACT_TECH_TITLE = re.compile(
    r"lab[- ]grown organs?|bioprint|tissue engineering|brain implants?|"
    r"quantum computers?|humanoid shape|ai invents|ai needs.*memory|"
    r"battery breakthrough|fusion gain|robot.*unfamiliar homes", re.I
)
TEXTBOOK_TITLE = re.compile(r"^(what (is|are)|explained)\b|explained( simply| in under)|the 60 second version", re.I)
GADGET_TITLE = re.compile(r"\b(usb|computers?|chips?|cpu|gpu|ram|transistor|semiconductor|robots?|ai|chatgpt|smartphones?|processors?|keyboards?|circuit boards?)\b", re.I)


def curiosity_locked(cfg: dict, s: dict) -> bool:
    """MAKOKOGW posts only curiosity/survival 4-beat scripts; textbook explainers stay out of the queue."""
    if PROFILE or cfg.get('channel_name') != 'MAKOKOGW' or cfg.get('curiosity_only', True) is False:
        return True
    title = s.get('title', '')
    if GADGET_TITLE.search(title):
        return False
    if TEXTBOOK_TITLE.search(title) or SPECULATIVE_TITLE.search(title) or ABSTRACT_TECH_TITLE.search(title):
        return False
    if s.get('narrative_style') == 'cause_effect_4beat':
        return True
    # Older-format science mysteries ("Why can an octopus regrow an arm?") still qualify.
    return s.get('theme') in CURIOSITY_THEMES and bool(CURIOSITY_TITLE.search(title))


def allowed_scripts(cfg: dict) -> list[dict]:
    """Scripts in the allowed themes, interleaved theme by theme (bank order kept inside a theme)."""
    themes = cfg.get("themes") or list(THEME_TEXT)
    pool = [s for s in all_scripts() if curiosity_locked(cfg, s)]
    queues = {t: [s for s in pool if s.get("theme") == t] for t in themes}
    if not PROFILE and cfg.get('channel_name') == 'MAKOKOGW':
        # Existing plans and ready videos retain precedence in plan.build.
        rng = random.Random(cfg.get('rotation_seed'))
        for theme, scripts in queues.items():
            groups = [[s for s in scripts if s.get('narrative_style') == 'cause_effect_4beat'],
                      [s for s in scripts if s.get('narrative_style') != 'cause_effect_4beat']]
            for group in groups:
                rng.shuffle(group)
            if rng.choice([True, False]):
                groups.reverse()
            mixed = []
            while any(groups):
                for group in groups:
                    if group:
                        mixed.append(group.pop())
            queues[theme] = mixed
    out: list[dict] = []
    while any(queues.values()):
        for t in themes:
            if queues[t]:
                out.append(queues[t].pop(0))
    priority = {sid: i for i, sid in enumerate(cfg.get('priority_script_ids', []))} \
        if not PROFILE and cfg.get('channel_name') == 'MAKOKOGW' else {}
    return sorted(out, key=lambda s: priority.get(s['id'], len(priority)))


def priority_ids(cfg: dict, used_ids: set[str]) -> list[str]:
    """Owner-ordered, unposted, eligible priorities; never affects another profile."""
    if PROFILE or cfg.get('channel_name') != 'MAKOKOGW':
        return []
    eligible = {s['id'] for s in allowed_scripts(cfg)}
    return list(dict.fromkeys(sid for sid in cfg.get('priority_script_ids', [])
                             if sid not in used_ids and sid in eligible))


def next_script(used_ids: set[str], cfg: dict, last_theme: str | None = None) -> dict | None:
    fresh = [s for s in allowed_scripts(cfg) if s["id"] not in used_ids]
    priority = priority_ids(cfg, used_ids)
    if priority:
        return next(s for s in fresh if s['id'] == priority[0])
    for s in fresh:
        if s.get("theme") != last_theme:  # never two Shorts in a row on the same subject
            return s
    if fresh:
        return fresh[0]
    if cfg.get("generate_scripts", True) and gemini.key():
        return _generate(cfg, [s["title"] for s in all_scripts()])
    return None


def _generate(cfg: dict, past_titles: list[str]) -> dict:
    themes = cfg.get("themes") or list(THEME_TEXT)
    n = len(list(GENERATED.glob("*.json"))) + 1
    theme = themes[n % len(themes)]
    prompt = (
        f"Write ONE original, evergreen YouTube Shorts narration script about {THEME_TEXT.get(theme, theme)}. "
        "Pick one format: a surprising 'why/how does X work' explainer, a 'what if' thought experiment "
        "(clearly hypothetical), or a real recent discovery explained simply. Title must read like something "
        "people search for.\n"
        "Rules: 85-120 words total; 6-9 short spoken sentences; first sentence is a curiosity hook; each "
        "sentence describes one concrete thing a viewer could picture; last sentence is a surprising payoff fact or a short question that invites comments; "
        "never end with follow/subscribe requests. Only include well established facts; say 'researchers are testing' for anything "
        "unproven. No made-up statistics, no medical or financial advice, no emojis.\n"
        f"Do NOT repeat any of these topics: {json.dumps(past_titles[-80:])}\n"
        'Return JSON: {"title": "max 70 chars, no hashtags", "sentences": ["..."], '
        '"tags": ["5-8 short tags"], "hashtags": ["#Science", "..."]}'
    )
    if cfg.get('channel_name') == 'MAKOKOGW':
        prompt += (
            '\nUse natural US English and familiar US units with metric equivalents where useful. '
            'Use four narrative beats: curiosity hook, specific problem, causal explanation, factual payoff. '
            'Do not copy another creator or invent danger, deadlines, statistics or search-volume claims. '
            'NASA and real scientific photographs remain the default visual plan. '
            'Runtime follows the actual narration; do not force facts into arbitrary timestamps.'
            ' Avoid speculative human-mind copying, lab-grown organ engineering, brain implants, '
            'and abstract AI/technology feasibility lectures. Prefer concrete personal stakes, '
            'bodily limits, survival, natural-world mysteries and factual cause-and-effect.'
            ' No computer, USB, chip, gadget, AI or robotics stories. '
            'Focus on Earth, planets, cosmic scale and natural biological mysteries. '
            'Target 50–55 seconds editorially, but measured narration determines the actual duration.'
        )

    def call() -> dict:
        s = gemini.text_json(cfg, prompt, temperature=0.9)
        if not _valid(s):
            raise ValueError("Gemini script failed validation")
        if not curiosity_locked(cfg, dict(s, theme=theme)):
            raise ValueError("Gemini script is outside the channel's approved topic patterns")
        return s

    s = retry(call, attempts=4, base_delay=10, label="Gemini script")
    slug = re.sub(r"[^a-z0-9]+", "-", s["title"].lower()).strip("-")[:40]
    s["id"] = f"gen-{n:03d}-{slug}"
    s["theme"] = theme
    s.setdefault("tags", [])
    s.setdefault("hashtags", ["#Science", "#Tech", "#Future"])
    save_json(GENERATED / f"{s['id']}.json", s)  # saved first so a retry reuses the same script
    log(f"Generated new {theme} script with Gemini: {s['title']}")
    return s
