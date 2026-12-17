import pytest

from remixlab.camelot import (
    ALL_KEYS, Key, Mode, best_shift, compatible_keys, from_camelot, is_compatible,
    parse_key, to_camelot,
)
from remixlab.errors import KeyParseError


@pytest.mark.parametrize("name,camelot", [
    ("C", "8B"), ("Am", "8A"), ("G", "9B"), ("Em", "9A"), ("F", "7B"), ("Dm", "7A"),
    ("B", "1B"), ("G#m", "1A"), ("F#", "2B"), ("Db", "3B"), ("Bbm", "3A"), ("E", "12B"),
    ("C#m", "12A"), ("Fm", "4A"), ("Eb", "5B"), ("Cm", "5A"),
])
def test_known_camelot_codes(name, camelot):
    assert parse_key(name).camelot == camelot


def test_camelot_is_a_bijection():
    codes = {k.camelot for k in ALL_KEYS}
    assert len(codes) == 24
    for key in ALL_KEYS:
        n, letter = to_camelot(key)
        assert from_camelot(n, letter) == key


@pytest.mark.parametrize("text,expected", [
    ("Am", Key(9, Mode.MINOR)), ("A minor", Key(9, Mode.MINOR)), ("a min", Key(9, Mode.MINOR)),
    ("C#", Key(1, Mode.MAJOR)), ("Db major", Key(1, Mode.MAJOR)), ("F♯m", Key(6, Mode.MINOR)),
    ("Bb", Key(10, Mode.MAJOR)), ("8a", Key(9, Mode.MINOR)), (" 12B ", Key(4, Mode.MAJOR)),
    ("Cb", Key(11, Mode.MAJOR)),
])
def test_parse_key(text, expected):
    assert parse_key(text) == expected


@pytest.mark.parametrize("bad", ["", "   ", "H", "13A", "0B", "8C", "Am7", "C##"])
def test_parse_key_rejects_garbage(bad):
    with pytest.raises(KeyParseError):
        parse_key(bad)


def test_compatible_keys_of_8A():
    assert {k.camelot for k in compatible_keys(parse_key("8A"))} == {"8A", "8B", "9A", "7A"}


def test_wheel_wraps_around():
    assert {k.camelot for k in compatible_keys(parse_key("12B"))} == {"12B", "12A", "1B", "11B"}
    assert {k.camelot for k in compatible_keys(parse_key("1A"))} == {"1A", "1B", "2A", "12A"}


def test_compatibility_is_symmetric():
    for a in ALL_KEYS:
        for b in ALL_KEYS:
            assert is_compatible(a, b) == is_compatible(b, a)


def test_best_shift_prefers_zero_then_small():
    am, c = parse_key("Am"), parse_key("C")
    assert best_shift(c, am) == (0, c)
    shift, new = best_shift(parse_key("Bm"), am)
    assert is_compatible(am, new) and abs(shift) <= 2


def test_best_shift_always_finds_something_within_6():
    for a in ALL_KEYS:
        for b in ALL_KEYS:
            result = best_shift(b, a)
            assert result is not None
            shift, new = result
            assert is_compatible(a, new) and abs(shift) <= 6
            # Never worse than plain transposition to the exact same key.
            exact = (a.tonic - b.tonic) % 12
            if a.mode is b.mode:
                assert abs(shift) <= min(exact, 12 - exact)


def test_key_validation():
    with pytest.raises(ValueError):
        Key(12, Mode.MAJOR)
    with pytest.raises(ValueError):
        best_shift(Key(0, Mode.MAJOR), Key(0, Mode.MAJOR), max_shift=7)
