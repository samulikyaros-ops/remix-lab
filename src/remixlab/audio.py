"""Loading and saving audio with explicit validation."""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from .errors import AudioLoadError

MIN_DURATION_S = 3.0


@dataclass(frozen=True)
class Audio:
    """Audio samples shaped (channels, n_samples), float32 in [-1, 1]."""

    samples: np.ndarray
    sr: int

    def __post_init__(self) -> None:
        if self.samples.ndim != 2:
            raise ValueError(f"samples must be 2-D (channels, n), got shape {self.samples.shape}")
        if self.sr <= 0:
            raise ValueError(f"sample rate must be positive, got {self.sr}")

    @property
    def channels(self) -> int:
        return int(self.samples.shape[0])

    @property
    def duration(self) -> float:
        return self.samples.shape[1] / self.sr

    def mono(self) -> np.ndarray:
        return self.samples.mean(axis=0)


def load(path: str | Path, sr: int | None = None, min_duration: float = MIN_DURATION_S) -> Audio:
    """Load any format ffmpeg/libsndfile can read, keeping channels.

    `sr=None` keeps the file's native sample rate.
    """
    import librosa  # heavy import, deferred

    p = Path(path)
    if not p.is_file():
        raise AudioLoadError(f"no such file: {p}")
    try:
        y, file_sr = librosa.load(p, sr=sr, mono=False)
    except Exception as exc:  # librosa/audioread raise many unrelated types
        raise AudioLoadError(f"cannot decode {p}: {exc}") from exc
    y = np.atleast_2d(np.asarray(y, dtype=np.float32))
    if y.size == 0:
        raise AudioLoadError(f"{p} contains no audio")
    if not np.all(np.isfinite(y)):
        raise AudioLoadError(f"{p} contains NaN or infinite samples")
    audio = Audio(y, int(file_sr))
    if audio.duration < min_duration:
        raise AudioLoadError(
            f"{p} is {audio.duration:.1f}s long; at least {min_duration:.0f}s is needed"
        )
    return audio


def _safe_samples(audio: Audio) -> np.ndarray:
    """(n, channels) samples, scaled down only if they would clip."""
    peak = float(np.max(np.abs(audio.samples))) if audio.samples.size else 0.0
    data = audio.samples / peak * 0.999 if peak > 1.0 else audio.samples
    return np.ascontiguousarray(data.T)


def save(audio: Audio, path: str | Path, overwrite: bool = False) -> Path:
    """Write audio. Format from the extension (.wav, .flac, .ogg). Never clips."""
    p = Path(path)
    if p.exists() and not overwrite:
        raise FileExistsError(f"{p} exists; pass overwrite=True (or --force) to replace it")
    p.parent.mkdir(parents=True, exist_ok=True)
    sf.write(p, _safe_samples(audio), audio.sr)
    return p


def encode_wav(audio: Audio) -> bytes:
    """16-bit WAV bytes, for playing or downloading in the UI."""
    buf = io.BytesIO()
    sf.write(buf, _safe_samples(audio), audio.sr, format="WAV", subtype="PCM_16")
    return buf.getvalue()
