"""Review-only scientific CGI routing; never invoked by scheduled publishing.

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
    ('magnetic_particles', r'\b(charged particles|magnetic field lines|magnetic reconnection)\b',
     'Use a reviewed field visualization with explanatory scale/time disclosure.'),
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