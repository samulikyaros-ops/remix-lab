"""Full analysis of one track: the "remix card"."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .audio import Audio, load
from .camelot import Key, compatible_keys
from .key_detect import KeyEstimate, detect_key
from .tempo import TempoEstimate, detect_tempo
from .transform import factor_for_semitones, key_after_speed

ANALYSIS_SR = 22050
# Whole-semitone speed-ups keep the result exactly in a key (useful for mashups).
SPEED_UP_SEMITONES = (1, 2, 3, 4)
SLOW_DOWN_SEMITONES = (-1, -2, -3)


@dataclass(frozen=True)
class SpeedOption:
    semitones: int
    factor: float
    bpm: float
    key: Key


@dataclass(frozen=True)
class RemixCard:
    path: str
    duration_s: float
    tempo: TempoEstimate
    key: KeyEstimate
    rms_db: float
    speed_options: tuple[SpeedOption, ...] = field(default=())

    @property
    def mix_with(self) -> tuple[Key, ...]:
        return compatible_keys(self.key.key)

    def to_dict(self) -> dict:
        return {
            "path": self.path,
            "duration_s": round(self.duration_s, 2),
            "bpm": self.tempo.bpm,
            "bpm_alternatives": [round(b, 2) for b in self.tempo.half_double],
            "beats": len(self.tempo.beats),
            "key": self.key.key.name,
            "camelot": self.key.key.camelot,
            "key_score": round(self.key.score, 3),
            "key_confidence": round(self.key.confidence, 3),
            "key_runners_up": [k.name for k, _ in self.key.ranking[1:4]],
            "mixes_with": [k.camelot for k in self.mix_with],
            "rms_db": round(self.rms_db, 1),
            "speed_options": [
                {"semitones": o.semitones, "factor": round(o.factor, 4),
                 "bpm": round(o.bpm, 1), "key": o.key.name, "camelot": o.key.camelot}
                for o in self.speed_options
            ],
        }


def analyze_audio(audio: Audio, path: str = "<memory>") -> RemixCard:
    import librosa

    y = audio.mono()
    if audio.sr != ANALYSIS_SR:
        y = librosa.resample(y, orig_sr=audio.sr, target_sr=ANALYSIS_SR)
    sr = ANALYSIS_SR
    tempo = detect_tempo(y, sr)
    key = detect_key(y, sr)
    rms = float(np.sqrt(np.mean(np.square(y))))
    rms_db = 20.0 * np.log10(max(rms, 1e-10))

    options = []
    for st in SPEED_UP_SEMITONES + SLOW_DOWN_SEMITONES:
        factor = factor_for_semitones(st)
        new_key, _ = key_after_speed(key.key, factor)
        options.append(SpeedOption(st, factor, tempo.bpm * factor, new_key))
    return RemixCard(path, audio.duration, tempo, key, rms_db, tuple(options))


def analyze_file(path: str | Path) -> RemixCard:
    return analyze_audio(load(path, sr=ANALYSIS_SR), str(path))


def format_card(card: RemixCard) -> str:
    d = card.to_dict()
    lines = [
        f"File:      {d['path']}",
        f"Duration:  {d['duration_s']:.1f} s",
        f"Tempo:     {d['bpm']:.1f} BPM  (could also be {d['bpm_alternatives'][0]:.1f} / {d['bpm_alternatives'][1]:.1f})",
        f"Key:       {d['key']} ({d['camelot']})  confidence {d['key_confidence']:.2f}"
        + ("  [low: check by ear]" if d["key_confidence"] < 0.05 else ""),
        f"           runners-up: {', '.join(d['key_runners_up'])}",
        f"Mixes with: {', '.join(d['mixes_with'])}",
        f"Loudness:  {d['rms_db']:.1f} dBFS RMS",
        "",
        "Speed options (whole semitones, stays in key):",
    ]
    for o in d["speed_options"]:
        lines.append(
            f"  {o['semitones']:+d} st  x{o['factor']:.3f}  -> {o['bpm']:6.1f} BPM, {o['key']} ({o['camelot']})"
        )
    return "\n".join(lines)
