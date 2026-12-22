from pathlib import Path

import pytest

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest
APP = str(Path(__file__).parents[1] / "src" / "remixlab" / "app.py")


def test_app_starts_without_errors():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert at.title[0].value == "remix-lab"


def test_key_matcher_suggests_a_shift():
    at = AppTest.from_file(APP, default_timeout=30).run()
    # Defaults: A = Am, B = F#, which do not fit as is.
    assert any("Shift song B" in w.value for w in at.warning)
    at.selectbox[1].set_value(0).run()  # B = C major, relative of Am
    assert any("already fits" in s.value for s in at.success)
