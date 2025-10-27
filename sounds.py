
# =========================================
# File: sounds.py
# =========================================
import os
import pygame
from typing import Optional

class SFX:
    def __init__(self, click=None, match=None, fail=None, hint=None, shuffle=None, win=None):
        self.click = click
        self.match = match
        self.fail = fail
        self.hint = hint
        self.shuffle = shuffle
        self.win = win
    def _play(self, snd: Optional[pygame.mixer.Sound]):
        try:
            if snd:
                snd.play()
        except Exception:
            pass
    def on_click(self): self._play(self.click)
    def on_match(self): self._play(self.match)
    def on_fail(self): self._play(self.fail)
    def on_hint(self): self._play(self.hint)
    def on_shuffle(self): self._play(self.shuffle)
    def on_win(self): self._play(self.win)
    def on_gameover(self): 
        snd = getattr(self, 'gameover', None)
        if snd is None:
            snd = self.fail
        self._play(snd)


def _safe_load(path: str, volume: float = 0.6):
    try:
        snd = pygame.mixer.Sound(path)
        snd.set_volume(volume)
        return snd
    except Exception as e:
        print(f"⚠️  Cannot load sound {path}: {e}")
        return None


def load_sfx(sfx_dir: str = 'sfx', mapping: dict | None = None, volume: float = 0.6) -> SFX:
    """Load sounds from folder. Missing files are ignored gracefully.
    Default filenames: click.wav, match.wav, fail.wav, hint.wav, shuffle.wav, win.wav
    (You can also use .ogg/.mp3 if supported by your system)
    """
    if mapping is None:
        mapping = {
            'click': 'click.wav',
            'match': 'match.wav',
            'fail': 'fail.wav',
            'hint': 'hint.wav',
            'shuffle': 'shuffle.wav',
            'win': 'win.wav',
            'gameover': 'gameover.wav',
        }
    def p(name):
        return os.path.join(sfx_dir, mapping.get(name, ''))

    # Mixer init if needed
    if not pygame.mixer.get_init():
        try:
            pygame.mixer.init()
        except Exception as e:
            print("⚠️  Mixer init failed:", e)

    return SFX(
        click=_safe_load(p('click'), volume),
        match=_safe_load(p('match'), volume),
        fail=_safe_load(p('fail'), volume),
        hint=_safe_load(p('hint'), volume),
        shuffle=_safe_load(p('shuffle'), volume),
        win=_safe_load(p('win'), volume),
        
    )
