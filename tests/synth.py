"""Deterministic test signals (sine chords, clicks). Test fixtures only, not app output."""

from __future__ import annotations

import numpy as np

SR = 22050


def tone(freqs: list[float], seconds: float, sr: int = SR) -> np.ndarray:
    t = np.arange(int(seconds * sr)) / sr
    y = sum(np.sin(2 * np.pi * f * t) for f in freqs) / max(len(freqs), 1)
    env = np.minimum(1.0, np.minimum(t / 0.01, (seconds - t) / 0.05))
    return (y * env).astype(np.float32)


def midi_hz(m: int) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def progression(tonic: int, minor: bool, seconds_per_chord: float = 1.0, repeats: int = 4) -> np.ndarray:
    """I-IV-V-I (or i-iv-V-i) with bass, rooted at pitch class `tonic` (octave 4)."""
    root = 60 + tonic
    third = 3 if minor else 4
    chords = [
        [0, third, 7],
        [5, 5 + (3 if minor else 4), 12],
        [7, 11, 14],  # V is major in both (harmonic minor)
        [0, third, 7],
    ]
    parts = []
    for _ in range(repeats):
        for ch in chords:
            notes = [midi_hz(root + i) for i in ch] + [midi_hz(root - 12 + ch[0])]
            parts.append(tone(notes, seconds_per_chord))
    return np.concatenate(parts)


def clicks(bpm: float, seconds: float, sr: int = SR) -> np.ndarray:
    y = np.zeros(int(seconds * sr), dtype=np.float32)
    period = 60.0 / bpm
    click = tone([1000.0, 2500.0], 0.03, sr)
    t = 0.0
    while t < seconds - 0.05:
        i = int(t * sr)
        y[i:i + len(click)] += click[: len(y) - i]
        t += period
    return y
