import numpy as np
import pytest
import soundfile as sf

from remixlab.analyze import analyze_audio, analyze_file
from remixlab.audio import Audio, load, save
from remixlab.camelot import Key, Mode
from remixlab.errors import AnalysisError, AudioLoadError
from remixlab.key_detect import detect_key, key_from_chroma
from remixlab.tempo import detect_tempo
from remixlab.transform import (
    change_speed, factor_for_semitones, key_after_speed, semitones_for_factor,
)
from synth import SR, clicks, progression, tone


@pytest.mark.parametrize("tonic,minor", [(0, False), (7, False), (2, False), (9, True), (4, True), (5, True)])
def test_detect_key_on_cadences(tonic, minor):
    est = detect_key(progression(tonic, minor), SR)
    assert est.key == Key(tonic, Mode.MINOR if minor else Mode.MAJOR), [str(k) for k, _ in est.ranking]


def test_key_from_flat_chroma_is_an_error():
    with pytest.raises(AnalysisError):
        key_from_chroma(np.ones(12))
    with pytest.raises(ValueError):
        key_from_chroma(np.ones(11))


@pytest.mark.parametrize("bpm", [90.0, 128.0, 140.0])
def test_detect_tempo_on_click_track(bpm):
    est = detect_tempo(clicks(bpm, 20.0), SR)
    candidates = (est.bpm, *est.half_double)
    assert any(abs(c - bpm) / bpm < 0.02 for c in candidates), est.bpm


def test_tempo_on_silence_is_an_error():
    with pytest.raises(AnalysisError):
        detect_tempo(np.zeros(SR * 10, dtype=np.float32), SR)


def test_semitone_factor_roundtrip():
    for st in (-6, -1, 0, 1, 3, 12):
        assert semitones_for_factor(factor_for_semitones(st)) == pytest.approx(st)
    with pytest.raises(ValueError):
        factor_for_semitones(13)
    with pytest.raises(ValueError):
        semitones_for_factor(float("nan"))


def test_change_speed_shifts_pitch_and_length():
    y = tone([440.0], 4.0)
    audio = Audio(np.stack([y, y]), SR)
    out = change_speed(audio, 1.25)
    assert out.channels == 2 and out.sr == SR
    assert out.duration == pytest.approx(audio.duration / 1.25, rel=1e-3)
    spectrum = np.abs(np.fft.rfft(out.samples[0]))
    peak_hz = np.argmax(spectrum) * SR / out.samples.shape[1]
    assert peak_hz == pytest.approx(550.0, rel=0.01)


def test_key_after_speed_reports_detuning():
    am = Key(9, Mode.MINOR)
    assert key_after_speed(am, factor_for_semitones(3)) == (Key(0, Mode.MINOR), 0.0)
    key, cents = key_after_speed(am, 1.25)  # +3.86 st
    assert key == Key(1, Mode.MINOR) and cents == pytest.approx(-13.7, abs=0.1)


def test_analyze_end_to_end(tmp_path):
    music = progression(9, True, seconds_per_chord=60 / 120 * 4, repeats=3)  # 4 beats/chord at 120 BPM
    beat = clicks(120.0, len(music) / SR)
    path = tmp_path / "song.wav"
    sf.write(path, (0.6 * music + 0.4 * beat), SR)
    card = analyze_file(path)
    d = card.to_dict()
    assert d["camelot"] == "8A"
    assert any(abs(b - 120) < 3 for b in (d["bpm"], *d["bpm_alternatives"]))
    plus3 = next(o for o in d["speed_options"] if o["semitones"] == 3)
    assert plus3["camelot"] == "5A"  # Am + 3 st = Cm


def test_load_rejects_missing_short_and_bad_files(tmp_path):
    with pytest.raises(AudioLoadError):
        load(tmp_path / "nope.wav")
    short = tmp_path / "short.wav"
    sf.write(short, tone([440.0], 1.0), SR)
    with pytest.raises(AudioLoadError):
        load(short)
    junk = tmp_path / "junk.mp3"
    junk.write_bytes(b"not audio at all")
    with pytest.raises(AudioLoadError):
        load(junk)


def test_save_refuses_to_overwrite(tmp_path):
    audio = Audio(np.zeros((1, SR * 4), dtype=np.float32), SR)
    p = save(audio, tmp_path / "a.wav")
    with pytest.raises(FileExistsError):
        save(audio, p)
    save(audio, p, overwrite=True)


def test_analyze_silence_fails_cleanly():
    with pytest.raises(AnalysisError):
        analyze_audio(Audio(np.zeros((1, SR * 10), dtype=np.float32), SR))
