"""Key detection: average chroma correlated with Krumhansl-Kessler key profiles."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .camelot import ALL_KEYS, Key, Mode
from .errors import AnalysisError

# Krumhansl & Kessler (1982) probe-tone profiles, tonic first.
_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


@dataclass(frozen=True)
class KeyEstimate:
    key: Key
    score: float  # Pearson correlation of the best key, -1..1
    confidence: float  # gap to the runner-up that is not the relative key, 0..2
    ranking: tuple[tuple[Key, float], ...]  # top 5


def key_from_chroma(chroma_profile: np.ndarray) -> KeyEstimate:
    """Estimate the key from a 12-bin pitch-class profile (C first)."""
    v = np.asarray(chroma_profile, dtype=np.float64)
    if v.shape != (12,):
        raise ValueError(f"chroma profile must have shape (12,), got {v.shape}")
    if not np.all(np.isfinite(v)) or np.ptp(v) < 1e-9:
        raise AnalysisError("no tonal content found (silence or noise?)")

    scores: list[tuple[Key, float]] = []
    for key in ALL_KEYS:
        profile = _MAJOR if key.mode is Mode.MAJOR else _MINOR
        rotated = np.roll(profile, key.tonic)
        scores.append((key, float(np.corrcoef(v, rotated)[0, 1])))
    scores.sort(key=lambda kv: kv[1], reverse=True)

    best_key, best_score = scores[0]
    # Relative major/minor share all notes and are a "near miss", not a rival.
    relative = Key((best_key.tonic + (9 if best_key.mode is Mode.MAJOR else 3)) % 12,
                   Mode.MINOR if best_key.mode is Mode.MAJOR else Mode.MAJOR)
    rival = next(s for k, s in scores[1:] if k != relative)
    return KeyEstimate(best_key, best_score, best_score - rival, tuple(scores[:5]))


def detect_key(y: np.ndarray, sr: int) -> KeyEstimate:
    """Estimate the key of mono audio `y`."""
    import librosa

    if y.ndim != 1:
        raise ValueError("detect_key expects mono audio")
    harmonic = librosa.effects.harmonic(y)  # drums smear the chroma
    chroma = librosa.feature.chroma_cqt(y=harmonic, sr=sr)
    energy = chroma.sum(axis=0)
    if energy.size == 0 or float(energy.max()) <= 0:
        raise AnalysisError("no tonal content found (silence?)")
    return key_from_chroma(chroma.mean(axis=1))
