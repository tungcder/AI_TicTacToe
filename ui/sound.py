"""Procedural sound effects generator for Tic-Tac-Toe AI.
Uses Python standard library array and math to synthesize clean, modern audio
without any external audio files or dependencies.
"""

import array
import math
from typing import Optional
import pygame


class SoundManager:
    def __init__(self) -> None:
        self.enabled: bool = True
        self._sound_click: Optional[pygame.mixer.Sound] = None
        self._sound_move_x: Optional[pygame.mixer.Sound] = None
        self._sound_move_o: Optional[pygame.mixer.Sound] = None
        self._sound_win: Optional[pygame.mixer.Sound] = None
        self._sound_draw: Optional[pygame.mixer.Sound] = None
        self._initialized: bool = False
        self._init_mixer()

    def _init_mixer(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self._create_sounds()
            self._initialized = True
        except Exception:
            self._initialized = False
            self.enabled = False

    def _create_sine_tone(
        self,
        freq_start: float,
        freq_end: float,
        duration_ms: float,
        volume: float = 0.25,
        decay_exp: float = 2.0,
    ) -> Optional[pygame.mixer.Sound]:
        try:
            sample_rate = 44100
            total_samples = int(sample_rate * (duration_ms / 1000.0))
            buf = array.array("h")
            phase = 0.0

            for i in range(total_samples):
                t = i / float(total_samples)
                # Frequency sweep
                freq = freq_start + (freq_end - freq_start) * t
                phase += 2.0 * math.pi * freq / sample_rate
                # Smooth envelope (attack + decay)
                attack = min(1.0, i / (0.05 * total_samples + 1))
                decay = math.pow(1.0 - t, decay_exp)
                envelope = attack * decay
                sample = int(32767 * volume * envelope * math.sin(phase))
                # 2 channels (stereo)
                buf.append(sample)
                buf.append(sample)

            return pygame.mixer.Sound(buffer=buf)
        except Exception:
            return None

    def _create_sounds(self) -> None:
        # Soft modern click
        self._sound_click = self._create_sine_tone(600, 400, 30, volume=0.15, decay_exp=4.0)
        # Move X: high crisp tech chime (C5 -> G5)
        self._sound_move_x = self._create_sine_tone(523.25, 783.99, 75, volume=0.22, decay_exp=2.5)
        # Move O: smooth warm tech chime (392.00 -> 523.25)
        self._sound_move_o = self._create_sine_tone(392.00, 523.25, 85, volume=0.22, decay_exp=2.2)
        # Win: bright victory ascending arpeggio tone
        self._sound_win = self._create_sine_tone(523.25, 1046.50, 320, volume=0.3, decay_exp=1.5)
        # Draw: subtle harmonic tone
        self._sound_draw = self._create_sine_tone(440.0, 349.23, 200, volume=0.2, decay_exp=2.0)

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        return self.enabled

    def play_click(self) -> None:
        if self.enabled and self._sound_click:
            try:
                self._sound_click.play()
            except Exception:
                pass

    def play_move_x(self) -> None:
        if self.enabled and self._sound_move_x:
            try:
                self._sound_move_x.play()
            except Exception:
                pass

    def play_move_o(self) -> None:
        if self.enabled and self._sound_move_o:
            try:
                self._sound_move_o.play()
            except Exception:
                pass

    def play_win(self) -> None:
        if self.enabled and self._sound_win:
            try:
                self._sound_win.play()
            except Exception:
                pass

    def play_draw(self) -> None:
        if self.enabled and self._sound_draw:
            try:
                self._sound_draw.play()
            except Exception:
                pass
