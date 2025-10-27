# =========================================
# File: icons.py
# =========================================
import os
import pygame
from typing import List

from config import TILE_SIZE, ICON_MARGIN

def load_icons(icon_dir: str, target_size: int | None = None) -> List[pygame.Surface]:
    """Load and scale all .png images in icon_dir (case-insensitive)."""
    if not os.path.isdir(icon_dir):
        raise FileNotFoundError(f"Icon folder not found: {icon_dir}")
    files = [f for f in sorted(os.listdir(icon_dir)) if f.lower().endswith('.png')]
    if not files:
        raise FileNotFoundError(f"No .png files found in {icon_dir}")

    if target_size is None:
        target_size = max(8, TILE_SIZE - ICON_MARGIN)

    icons: List[pygame.Surface] = []
    for fname in files:
        path = os.path.join(icon_dir, fname)
        try:
            img = pygame.image.load(path).convert_alpha()
        except Exception as e:
            print(f"⚠️  Failed to load {path}: {e}")
            continue
        w, h = img.get_size()
        scale = min(target_size / max(w, h), 1.0)  # avoid upscaling
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))
        if (new_w, new_h) != (w, h):
            img = pygame.transform.smoothscale(img, (new_w, new_h))
        icons.append(img)

    if len(icons) < 2:
        raise RuntimeError("Need at least 2 valid PNG icons.")
    return icons
