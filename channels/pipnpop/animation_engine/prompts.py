"""Prompt + reference builder that keeps character identity consistent."""

STYLE = (
    "warm, colourful, expressive 2D cartoon style, soft gouache and watercolour textures, "
    "golden hour lighting, hand-drawn linework, studio animation quality for children"
)

NEGATIVE_PROMPT = (
    "photorealistic, 3D CGI, live action, extra characters, duplicate persons, "
    "two pips, deformed limbs, extra fingers, text, watermark, blurry, lowres"
)

CHARACTER_DESCRIPTIONS: dict[str, str] = {
    "Pip": (
        "Pip: an 8-year-old girl with bright red braided hair, large warm brown eyes, "
        "wearing teal denim overalls with brass buttons and a mustard-yellow long-sleeved shirt"
    ),
    "Pop": (
        "Pop: a small translucent sky-blue balloon-shaped creature with gentle soft glow, "
        "two big curious dark eyes, tiny nubby hands and no mouth when floating silently"
    ),
    "Barnaby": (
        "Barnaby: a large fluffy round blue bear-like gentle creature with cream-coloured tummy, "
        "wearing small round spectacles on his nose and a forest-green knitted vest"
    ),
    "Flick": (
        "Flick: a tiny ginger-and-cream squirrel-fox with an oversized bushy tail and bright curious eyes"
    ),
}

def build_shot_prompt(shot: dict, scene: dict) -> str:
    chars = [CHARACTER_DESCRIPTIONS[c] for c in shot.get("characters", []) if c in CHARACTER_DESCRIPTIONS]
    char_block = "; ".join(chars) or "scenic background, no characters"
    action = shot.get("dialogue_text") or scene.get("title", "")
    return (
        f"{STYLE}. Scene: {scene.get('title', '')}. Exactly {len(chars)} character(s): {char_block}. "
        f"Action: {action}. Character speaking: {shot.get('speaking') or 'none'}."
    )

def shot_references(characters: list[str]) -> list[str]:
    return [f"channels/pipnpop/production/S01E01/artwork/character_{c.lower()}.png" for c in characters]
