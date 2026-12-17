"""Transformations of existing audio. Nothing here synthesizes new musical content."""

from __future__ import annotations

import math

import numpy as np

from .audio import Audio
from .camelot import Key

MIN_FACTOR = 0.5
MAX_FACTOR = 2.0


def semitones_for_factor(factor: float) -> float:
    """Pitch change (semitones) caused by playing audio `factor` times faster."""
    _check_factor(factor)
    return 12.0 * math.log2(factor)


def factor_for_semitones(semitones: float) -> float:
    """Speed factor that raises pitch by exactly `semitones` (tape-style)."""
    factor = 2.0 ** (semitones / 12.0)
    _check_factor(factor)
    return factor


def _check_factor(factor: float) -> None:
    if not isinstance(factor, (int, float)) or not math.isfinite(factor):
        raise ValueError(f"speed factor must be a finite number, got {factor!r}")
    if not MIN_FACTOR <= factor <= MAX_FACTOR:
        raise ValueError(f"speed factor must be within {MIN_FACTOR}..{MAX_FACTOR}, got {factor}")


def change_speed(audio: Audio, factor: float) -> Audio:
    """Tape-style speed change ("sped up" / "slowed"): tempo and pitch move together.

    factor > 1 is faster and higher; factor < 1 is slower and lower.
    """
    import librosa

    _check_factor(factor)
    if factor == 1.0:
        return audio
    # Same sample rate, n / factor samples: playback is `factor` times faster.
    y = librosa.resample(audio.samples, orig_sr=audio.sr * factor, target_sr=audio.sr, axis=-1)
    return Audio(np.ascontiguousarray(y, dtype=np.float32), audio.sr)


def key_after_speed(key: Key, factor: float) -> tuple[Key, float]:
    """Nearest key after a speed change and the detuning left over, in cents.

    A factor that is not a whole number of semitones leaves the song "between
    keys"; |cents| above ~20 makes key-matched mashups sound off.
    """
    shift = semitones_for_factor(factor)
    nearest = round(shift)
    return key.transpose(nearest), round((shift - nearest) * 100.0, 1)
