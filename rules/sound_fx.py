"""Synthesized retro sound effects using pygame.mixer (no external audio files)."""

from array import array
import math
import random
import pygame


class SoundManager:
    """Generates and plays lightweight 16-bit PCM sound effects."""

    def __init__(self):
        self.enabled = True
        self.available = False
        self.sounds = {}
        self._init_mixer()

    def _init_mixer(self):
        """Initialize audio safely so missing audio hardware never crashes the game."""
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            init_info = pygame.mixer.get_init()
            if init_info is None:
                return

            sample_rate, _, channels = init_info
            self.sounds = {
                "eat": self._build_tone(
                    [(523, 523, 0.06), (784, 988, 0.11)],
                    sample_rate,
                    channels,
                    volume=0.78,
                ),
                "click": self._build_tone(
                    [(680, 620, 0.035)],
                    sample_rate,
                    channels,
                    volume=0.20,
                ),
                "dir_click": self._build_tone(
                    [(740, 580, 0.06)],
                    sample_rate,
                    channels,
                    volume=0.60,
                ),
                "move": self._build_rub_sound(
                    sample_rate,
                    channels,
                    duration=0.055,
                    volume=0.28,
                ),
                "game_over": self._build_tone(
                    [(400, 130, 0.36)],
                    sample_rate,
                    channels,
                    volume=0.85,
                ),
                "win": self._build_tone(
                    [(523, 523, 0.08), (659, 659, 0.08), (784, 1046, 0.20)],
                    sample_rate,
                    channels,
                    volume=0.75,
                ),
            }
            self.available = True
        except pygame.error:
            self.available = False

    def _build_tone(self, segments, sample_rate, channels, volume=0.50):
        """Synthesize a smooth sine-wave sound effect from (start_hz, end_hz, sec) segments."""
        samples = array("h")
        phase = 0.0

        for freq_start, freq_end, duration in segments:
            total = max(1, int(sample_rate * duration))
            for i in range(total):
                t = i / max(1, total - 1)
                freq = freq_start + (freq_end - freq_start) * t

                fade_in = min(1.0, t / 0.08)
                fade_out = min(1.0, (1.0 - t) / 0.20)
                env = min(fade_in, fade_out)

                phase += 2.0 * math.pi * freq / sample_rate
                amp = int(32767 * volume * env * math.sin(phase))
                amp = max(-32767, min(32767, amp))

                for _ in range(channels):
                    samples.append(amp)

        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _build_rub_sound(self, sample_rate, channels, duration=0.055, volume=0.28):
        """Synthesize a soft rubbing/slithering sound using smoothed filtered noise."""
        samples = array("h")
        total = max(1, int(sample_rate * duration))
        prev = 0.0
        alpha = 0.16

        for i in range(total):
            t = i / max(1, total - 1)
            white = random.uniform(-1.0, 1.0)
            prev = prev + alpha * (white - prev)

            env = math.sin(math.pi * t)
            amp = int(32767 * volume * env * prev * 2.2)
            amp = max(-32767, min(32767, amp))

            for _ in range(channels):
                samples.append(amp)

        return pygame.mixer.Sound(buffer=samples.tobytes())

    def toggle(self):
        """Toggle sound effects on or off."""
        self.enabled = not self.enabled

    def play(self, name):
        """Play a named sound effect if enabled and audio is available."""
        if not self.enabled or not self.available:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()