# =========================================
# File: models.py
# =========================================
from dataclasses import dataclass

@dataclass
class Tile:
    kind: int  # -1 = empty, >=0 index to icons list

