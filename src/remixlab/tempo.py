"""Tempo and beat tracking (librosa backend; beat_this can be added later)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .errors import AnalysisError


@dataclass(frozen=True)
class TempoEstimate:
    bpm: float
    beats: np.ndarray  # beat times in seconds

    @property
    def half_double(self) -> tuple[float, float]:
        """Octave-error alternatives: trackers often report half or double tempo."""
        return self.bpm / 2, self.bpm * 2


def detect_tempo(y: np.ndarray, sr: int) -> TempoEstimate:
    import librosa

    if y.ndim != 1:
        raise ValueError("detect_tempo expects mono audio")
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    if float(onset_env.max(initial=0.0)) <= 0:
        raise AnalysisError("no rhythmic onsets found (silence or a sustained tone?)")
    tempo, beats = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, units="time")
    bpm = float(np.atleast_1d(tempo)[0])
    if not np.isfinite(bpm) or bpm <= 0 or len(beats) < 4:
        raise AnalysisError("could not find a steady beat")
    # Beat times are quantized to the analysis hop (~23 ms), which biases a
    # single interval by several BPM. The slope of a least-squares line through
    # all beat times averages that quantization out.
    period = float(np.polyfit(np.arange(len(beats)), beats, 1)[0])
    refined = 60.0 / period if period > 0 else bpm
    if abs(refined - bpm) / bpm < 0.05:  # only refine, never jump to another tempo
        bpm = refined
    return TempoEstimate(round(bpm, 2), np.asarray(beats, dtype=np.float64))
