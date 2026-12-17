import json

import soundfile as sf

from remixlab.cli import main
from synth import SR, progression


def test_compat_cli(capsys):
    assert main(["compat", "Am", "C"]) == 0
    assert "already compatible" in capsys.readouterr().out
    assert main(["compat", "Am", "F#"]) == 0
    assert "Shift" in capsys.readouterr().out
    assert main(["compat", "Am", "H"]) == 2


def test_speed_and_analyze_cli(tmp_path, capsys):
    src = tmp_path / "s.wav"
    sf.write(src, progression(0, False), SR)
    out = tmp_path / "fast.wav"
    assert main(["speed", str(src), "--semitones", "2", "-o", str(out)]) == 0
    assert out.exists()
    assert main(["speed", str(src), "--semitones", "2", "-o", str(out)]) == 2  # no overwrite
    capsys.readouterr()
    assert main(["analyze", str(out), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["camelot"] == "10B"  # C + 2 st = D
