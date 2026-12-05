"""Scientific CGI candidates and optional pre-approved local clip insertion.

Keywords nominate a scene for review, not proof of subject accuracy or asset rights.
Photos remain the fallback and no Blender installation/render runs from this module.
"""
from __future__ import annotations

import re

RULES = (
    ('mine_cooling', r'\b(ice melts|melting ice|chilled water|ice slurry|cooling pipes)\b',
     'A cutaway may show heat transfer and cooling circulation, without invented plant specifications.'),
    ('mars_entry', r'\b(heat shield|compressed gas|atmospheric entry|entry heating)\b',
     'A reviewed Mars-entry cutaway may show compression heating and a protective heat shield.'),
    ('earth_dynamo', r'\b(liquid iron|outer core|geodynamo)\b',
     'A scientific cutaway may explain the liquid outer core; never imply direct camera footage.'),
    ('blood_flow', r'\b(blood flow|bloodstream|red blood cells|arteries|capillaries|heart pumps)\b',
     'A reviewed circulation cutaway may show blood moving through vessels, labelled as illustration.'),
    ('magnetic_particles', r'\b(charged particles|magnetic field lines|magnetic reconnection)\b',
     'Use a reviewed field visualization with explanatory scale/time disclosure.'),
    ('cavitation_joint', r'\b(synovial fluid|joint cavitation|joint capsule)\b', 'Joint separation; sound origin remains debated.'),
    ('peristalsis_stomach', r'\b(peristalsis|esophageal|esophagus)\b', 'Coordinated muscle motion through the esophagus.'),
    ('catalase_foam', r'\b(catalase|hydrogen peroxide)\b', 'Oxygen released by catalyzed peroxide decomposition.'),
    ('alveoli_expansion', r'\b(alveoli|trapped lung air|lung overexpansion)\b', 'Compressed-gas ascent context must be explicit.'),
    ('plug_door_pressure', r'\b(plug door|plug-door|cabin pressure)\b', 'Pressure difference, stops and latches; not every door design.'),
    ('submarine_pressure', r'\b(submarine hull|pressure hull|hull compression|external water pressure)\b',
     'Generic hull loading only; deformation is exaggerated, not a predicted failure depth or hatch-escape procedure.'),
)


def scene_plan(script: dict, cfg: dict) -> list[dict]:
    """Explicit per-sentence eligibility, disabled for other channels and ordinary scenery."""
    enabled = cfg.get('channel_name') == 'MAKOKOGW' and cfg.get('real_images_only') is True
    photos = script.get('photos') or []
    result = []
    for i, sentence in enumerate(script.get('sentences') or []):
        match = next((r for r in RULES if re.search(r[1], sentence, re.I)), None) if enabled else None
        photo = photos[i] if i < len(photos) else None
        result.append({
            'sentence_index': i,
            'default': 'nasa_photo' if isinstance(photo, dict) and photo.get('source') == 'nasa' else 'real_photo',
            'candidate': match[0] if match else None,
            'reason': match[2] if match else 'Keep authentic subject-matched imagery.',
            'status': 'review_required' if match else 'photographic',
            'requirements': ['scientific_review', 'asset_licence', 'render_sha256', 'measured_render_time'] if match else [],
        })
    return result

# --- Modular explainer library -------------------------------------------------
# Each scene is a reusable spec. A clip is only returned for insertion when its
# file exists AND its SHA-256 matches a human approval in explainers/approved.json.
import hashlib
import json
from pathlib import Path

LIBRARY_DIR = Path(__file__).resolve().parents[1] / 'explainers'

LIBRARY = {
    'magnetic_particles': {'title': 'Magnetic reconnection', 'seconds': 4,
        'shots': ['Two opposing field-line bundles approach', 'Lines snap and reconnect', 'Charged particles accelerate outward'],
        'label': 'Scientific illustration'},
    'blood_flow': {'title': 'Blood flow', 'seconds': 4,
        'shots': ['Artery cross-section', 'Red blood cells flow with the pulse', 'Branching into capillaries'],
        'label': 'Scientific illustration'},
    'earth_dynamo': {'title': 'Earth dynamo', 'seconds': 4,
        'shots': ['Earth cut open to the outer core', 'Convecting liquid iron', 'Field lines emerging'],
        'label': 'Scientific illustration'},
    'mars_entry': {'title': 'Mars entry heating', 'seconds': 4,
        'shots': ['Capsule enters thin atmosphere', 'Compressed gas glows ahead of heat shield'],
        'label': 'Scientific illustration'},
    'mine_cooling': {'title': 'Deep-mine cooling', 'seconds': 4,
        'shots': ['Hot rock tunnel cutaway', 'Chilled water loops through pipes', 'Air cools at the rock face'],
        'label': 'Scientific illustration'},
}

# Briefs are NOT render approvals. Missing optional specifications cannot stop posting.
try:
    LIBRARY.update(json.loads((LIBRARY_DIR / 'scenes.json').read_text()))
except (OSError, ValueError, TypeError):
    pass


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def approved_clip(candidate: str | None, root: Path = LIBRARY_DIR) -> Path | None:
    """Return the clip only if a reviewer approved this exact file's hash."""
    if not candidate or candidate not in LIBRARY:
        return None
    try:
        approvals = json.loads((root / 'approved.json').read_text())
    except (OSError, ValueError):
        return None
    entry = approvals.get(candidate) or {}
    clip = root / f'{candidate}.mp4'
    if (not entry.get('sha256') or not entry.get('scientific_review')
            or not entry.get('rights_review') or not entry.get('disclosure')
            or not entry.get('render_seconds') or not clip.is_file()):
        return None
    return clip if _sha256(clip) == entry['sha256'] else None


def insertion_plan(script: dict, cfg: dict, root: Path = LIBRARY_DIR) -> list[dict]:
    """Per-sentence plan: approved clip path where available, otherwise the photo default."""
    out = []
    for item in scene_plan(script, cfg):
        clip = approved_clip(item['candidate'], root)
        out.append({**item, 'clip': str(clip) if clip else None,
                    'status': 'approved_clip' if clip else item['status']})
    return out


def apply_clips(script: dict, cfg: dict, segs, timeline, total: float, root: Path = LIBRARY_DIR):
    """One mechanism cutaway maximum; exact script-line cues, not keyword-only authorization.

    Only replace an interval backed by a valid local approval. Preserve the photo before
    and after the four-second insert; never call Blender in scheduled production.
    """
    if cfg.get('channel_name') not in {'MAKOKOGW', 'Uriel.'} or cfg.get('real_images_only') is not True:
        return segs
    mechanism = {i for b in script.get('story_beats', []) if b.get('beat') == 'mechanism'
                 for i in b.get('sentence_indices', [])}
    for cue in script.get('explainer_cues', []):
        i, scene = cue.get('sentence_index'), cue.get('scene')
        if i not in mechanism or not isinstance(i, int) or not 0 <= i < len(timeline):
            continue
        clip = approved_clip(scene, root)
        if clip is None:
            continue
        start = timeline[i][0]
        end = min(timeline[i][1], start + LIBRARY[scene]['seconds'], total)
        if end - start < .3:
            continue
        out = []
        for path, a, b in segs:
            if b <= start or a >= end:
                out.append((path, a, b))
                continue
            if a < start:
                out.append((path, a, start))
            if b > end:
                out.append((path, end, b))
        out.append((clip, start, end))
        script['_cutaway'] = {'scene': scene, 'sentence_index': i, 'sha256': _sha256(clip)}
        return sorted(out, key=lambda row: row[1])
    return segs
