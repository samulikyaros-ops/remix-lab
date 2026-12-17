"""Musical keys, the Camelot wheel, and harmonic compatibility.

Pitch classes: 0=C, 1=C#/Db, ..., 11=B.
Camelot: major keys are the "B" ring, minor keys the "A" ring; neighbouring
numbers are a perfect fifth apart, and nA/nB are relative minor/major.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from .errors import KeyParseError

SHARP_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
# Conventional spellings used by DJs and most key-detection tools.
DISPLAY_NAMES = ("C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")

_NOTE_TO_PC = {
    "C": 0, "B#": 0,
    "C#": 1, "DB": 1,
    "D": 2,
    "D#": 3, "EB": 3,
    "E": 4, "FB": 4,
    "F": 5, "E#": 5,
    "F#": 6, "GB": 6,
    "G": 7,
    "G#": 8, "AB": 8,
    "A": 9,
    "A#": 10, "BB": 10,
    "B": 11, "CB": 11,
}


class Mode(str, Enum):
    MAJOR = "major"
    MINOR = "minor"


@dataclass(frozen=True, order=True)
class Key:
    tonic: int  # pitch class 0..11
    mode: Mode

    def __post_init__(self) -> None:
        if not isinstance(self.tonic, int) or not 0 <= self.tonic <= 11:
            raise ValueError(f"tonic must be an int pitch class 0..11, got {self.tonic!r}")
        if not isinstance(self.mode, Mode):
            raise ValueError(f"mode must be a Mode, got {self.mode!r}")

    @property
    def name(self) -> str:
        suffix = "m" if self.mode is Mode.MINOR else ""
        return f"{DISPLAY_NAMES[self.tonic]}{suffix}"

    @property
    def camelot(self) -> str:
        number, letter = to_camelot(self)
        return f"{number}{letter}"

    def transpose(self, semitones: int) -> "Key":
        return Key((self.tonic + semitones) % 12, self.mode)

    def __str__(self) -> str:
        return f"{self.name} ({self.camelot})"


ALL_KEYS: tuple[Key, ...] = tuple(Key(pc, mode) for mode in Mode for pc in range(12))


def to_camelot(key: Key) -> tuple[int, str]:
    """Return the Camelot (number 1..12, letter 'A'|'B') of a key."""
    major_tonic = key.tonic if key.mode is Mode.MAJOR else (key.tonic + 3) % 12
    fifths_from_c = (7 * major_tonic) % 12  # position of the major key on the circle of fifths
    number = (fifths_from_c + 7) % 12 + 1  # C major is 8B
    return number, ("B" if key.mode is Mode.MAJOR else "A")


def from_camelot(number: int, letter: str) -> Key:
    if not isinstance(number, int) or not 1 <= number <= 12:
        raise KeyParseError(f"Camelot number must be 1..12, got {number!r}")
    letter = letter.upper()
    if letter not in ("A", "B"):
        raise KeyParseError(f"Camelot letter must be 'A' or 'B', got {letter!r}")
    fifths_from_c = (number - 8) % 12
    major_tonic = (7 * fifths_from_c) % 12  # 7 is its own inverse mod 12
    if letter == "B":
        return Key(major_tonic, Mode.MAJOR)
    return Key((major_tonic + 9) % 12, Mode.MINOR)


_CAMELOT_RE = re.compile(r"^\s*(1[0-2]|[1-9])\s*([ABab])\s*$")
_NAME_RE = re.compile(
    r"^\s*([A-Ga-g])\s*([#♯b♭]?)\s*(m|min|minor|maj|major|M)?\s*$"
)


def parse_key(text: str) -> Key:
    """Parse 'Am', 'A minor', 'C#', 'Db major', 'F#m', '8A', '12b'."""
    if not isinstance(text, str) or not text.strip():
        raise KeyParseError(f"empty key string: {text!r}")
    m = _CAMELOT_RE.match(text)
    if m:
        return from_camelot(int(m.group(1)), m.group(2))
    m = _NAME_RE.match(text)
    if not m:
        raise KeyParseError(f"cannot parse key: {text!r}")
    letter, accidental, quality = m.groups()
    accidental = {"♯": "#", "♭": "b"}.get(accidental, accidental)
    note = letter.upper() + accidental.upper()
    if note not in _NOTE_TO_PC:
        raise KeyParseError(f"unknown note: {text!r}")
    mode = Mode.MINOR if quality in ("m", "min", "minor") else Mode.MAJOR
    return Key(_NOTE_TO_PC[note], mode)


def compatible_keys(key: Key) -> tuple[Key, ...]:
    """Keys that mix harmonically with `key` on the Camelot wheel.

    Same key, one step either way around the wheel, and the relative
    major/minor. Ordered from safest to boldest.
    """
    number, letter = to_camelot(key)
    other = "A" if letter == "B" else "B"
    return (
        key,
        from_camelot(number, other),
        from_camelot(number % 12 + 1, letter),
        from_camelot((number - 2) % 12 + 1, letter),
    )


def is_compatible(a: Key, b: Key) -> bool:
    return b in compatible_keys(a)


def best_shift(source: Key, target: Key, max_shift: int = 6) -> tuple[int, Key] | None:
    """Smallest transposition (in semitones) that makes `source` mix with `target`.

    Returns (semitones, new_key), preferring the smallest |shift| and, on a
    tie, an exact key match, then downward shifts (pitching down sounds less
    artificial than pitching up). None if nothing within `max_shift` works.
    """
    if not 0 <= max_shift <= 6:
        raise ValueError("max_shift must be within 0..6 semitones")
    compatible_shifts = [
        s for s in range(-max_shift, max_shift + 1) if is_compatible(target, source.transpose(s))
    ]
    if not compatible_shifts:
        return None

    def rank(shift: int) -> tuple[int, int, int]:
        exact = 0 if source.transpose(shift) == target else 1
        return (abs(shift), exact, 0 if shift <= 0 else 1)

    shift = min(compatible_shifts, key=rank)
    return shift, source.transpose(shift)
