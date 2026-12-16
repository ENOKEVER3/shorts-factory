"""Photographic presentation for real-photo channels (MAKOKOGW, Uriel); never invents imagery."""
from __future__ import annotations

from pathlib import Path


CHANNELS = {'MAKOKOGW', 'Uriel.'}


def channel(cfg: dict) -> bool:
    """Named real-photo channels, or a profile that asks for the same look in its own config."""
    return cfg.get('channel_name') in CHANNELS or cfg.get('documentary_style') is True


def enabled(cfg: dict) -> bool:
    return channel(cfg) and cfg.get('real_images_only') is True


def prepare_photo(source: Path, destination: Path, size=(1620, 2880), framing='preserve') -> Path:
    """Prepare EXIF-correct portrait photos with explicit framing.

    The default preserves landscape subjects over softened edges. Uriel's cover mode
    fills the frame by centre-cropping, without blurred margins or stretching.
    No invented detail or AI upscaling.
    """
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps

    width, height = size
    with Image.open(source) as original:
        photo = ImageOps.exif_transpose(original).convert('RGB')
    ratio = photo.width / photo.height
    target = width / height
    if framing == 'cover' or abs(ratio / target - 1) <= 0.15:
        frame = ImageOps.fit(photo, size, method=Image.Resampling.LANCZOS)
    else:
        frame = ImageOps.fit(photo, size, method=Image.Resampling.LANCZOS)
        frame = ImageEnhance.Brightness(frame.filter(ImageFilter.GaussianBlur(width / 45))).enhance(0.45)
        # Reserve the lower safe area for captions, keep the actual photograph sharp and intact.
        foreground = ImageOps.contain(photo, (width, int(height * 0.70)), method=Image.Resampling.LANCZOS)
        y = max(0, int(height * 0.42 - foreground.height / 2))
        frame.paste(foreground, ((width - foreground.width) // 2, y))
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.save(destination, quality=95, subsampling=0)
    return destination


def camera_move(index: int, frames: int) -> str:
    """Slow, bounded movement; never claim still-image motion is moving footage."""
    ease = f'(0.5-0.5*cos(PI*on/{max(frames - 1, 1)}))'
    zoom = f'1.0+0.035*{ease}' if index % 2 == 0 else f'1.035-0.035*{ease}'
    return f"z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"