"""Browser UI: `streamlit run src/remixlab/app.py` (or double-click `Start remix-lab.command`)."""

from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path

import streamlit as st

from remixlab.analyze import ANALYSIS_SR, RemixCard, analyze_audio
from remixlab.audio import Audio, encode_wav, load
from remixlab.camelot import ALL_KEYS, best_shift, compatible_keys, is_compatible
from remixlab.errors import RemixLabError
from remixlab.transform import change_speed, factor_for_semitones, key_after_speed

AUDIO_TYPES = ["mp3", "wav", "flac", "m4a", "ogg", "aac", "aiff"]


@st.cache_data(show_spinner=False, max_entries=8)
def _load(data: bytes, suffix: str, sr: int | None) -> Audio:
    # Decoders (ffmpeg) need a real file; the temp file is removed right after.
    with tempfile.NamedTemporaryFile(suffix=suffix) as tmp:
        tmp.write(data)
        tmp.flush()
        return load(tmp.name, sr=sr)


@st.cache_data(show_spinner=False, max_entries=8)
def _analyze(data: bytes, suffix: str, name: str) -> RemixCard:
    return analyze_audio(_load(data, suffix, ANALYSIS_SR), name)


@st.cache_data(show_spinner=False, max_entries=16)
def _render_speed(data: bytes, suffix: str, factor: float) -> bytes:
    return encode_wav(change_speed(_load(data, suffix, None), factor))


def _key_label(key) -> str:
    return f"{key.name} ({key.camelot})"


def _speed_section(card: RemixCard, data: bytes, suffix: str, stem: str) -> None:
    st.subheader("Sped up / slowed")
    st.caption(
        "Tempo and pitch change together, like TikTok sped-up remixes. "
        "Whole-semitone steps keep the song exactly in a key, which matters for mashups."
    )
    mode = st.segmented_control(
        "Mode", ["Stay in key (semitones)", "Any speed (%)"], default="Stay in key (semitones)",
        label_visibility="collapsed",
    )
    if mode == "Any speed (%)":
        percent = st.slider("Speed change, %", -30, 40, 20, step=1, format="%+d%%")
        factor = 1.0 + percent / 100.0
    else:
        semitones = st.select_slider(
            "Semitones", options=[-4, -3, -2, -1, 1, 2, 3, 4, 5], value=3,
            format_func=lambda s: f"{s:+d}",
        )
        factor = factor_for_semitones(semitones)

    new_key, cents = key_after_speed(card.key.key, factor)
    c1, c2, c3 = st.columns(3)
    c1.metric("Speed", f"x{factor:.3f}")
    c2.metric("New tempo", f"{card.tempo.bpm * factor:.1f} BPM")
    c3.metric("New key", _key_label(new_key))
    if abs(cents) >= 20:
        st.warning(
            f"This speed leaves the song {cents:+.0f} cents off any key. Fine on its own, "
            "but it will clash in a mashup. Use 'Stay in key' for mashups."
        )

    if st.button("Render", type="primary", icon=":material/play_arrow:"):
        with st.spinner("Rendering..."):
            st.session_state["render"] = (factor, _render_speed(data, suffix, factor))
    render = st.session_state.get("render")
    if render and render[0] == factor:
        st.audio(render[1], format="audio/wav")
        st.download_button(
            "Download WAV", render[1], file_name=f"{stem}_x{factor:.3f}.wav",
            mime="audio/wav", icon=":material/download:",
        )


def _analysis_section(card: RemixCard) -> None:
    d = card.to_dict()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tempo", f"{d['bpm']:.1f} BPM", help=f"Could also be {d['bpm_alternatives'][0]:.1f} or {d['bpm_alternatives'][1]:.1f}")
    c2.metric("Key", d["key"])
    c3.metric("Camelot", d["camelot"])
    c4.metric("Length", f"{int(d['duration_s'] // 60)}:{int(d['duration_s'] % 60):02d}")
    if d["key_confidence"] < 0.05:
        st.info(f"Key is uncertain. Other candidates: {', '.join(d['key_runners_up'])}. Check by ear.")
    st.markdown(
        "**Mixes well with:** " + ", ".join(_key_label(k) for k in card.mix_with)
    )


def _compat_section() -> None:
    st.subheader("Can two songs be mashed up?")
    labels = [_key_label(k) for k in ALL_KEYS]
    c1, c2 = st.columns(2)
    a = ALL_KEYS[c1.selectbox("Song A key", range(24), index=21, format_func=labels.__getitem__)]
    b = ALL_KEYS[c2.selectbox("Song B key", range(24), index=6, format_func=labels.__getitem__)]
    if is_compatible(a, b):
        st.success(f"Yes: {_key_label(b)} already fits {_key_label(a)}.")
        return
    result = best_shift(b, a)
    if result is None:
        st.error("No shift within 6 semitones makes these fit.")
        return
    shift, new_key = result
    st.warning(f"Not as is. Shift song B by {shift:+d} semitones to {_key_label(new_key)}.")
    st.caption("Compatible with A: " + ", ".join(_key_label(k) for k in compatible_keys(a)))


def main() -> None:
    st.set_page_config(page_title="remix-lab", page_icon=":material/graphic_eq:", layout="centered")
    st.title("remix-lab")
    st.caption("Analyzes and transforms existing songs. Never generates music.")

    tab_song, tab_keys = st.tabs(["Song", "Key matcher"])
    with tab_song:
        upload = st.file_uploader("Drop a song here", type=AUDIO_TYPES)
        if upload is None:
            st.info("Drag an mp3/wav/m4a file into the box above.")
        else:
            data = upload.getvalue()
            suffix = Path(upload.name).suffix.lower() or ".mp3"
            digest = hashlib.sha1(data).hexdigest()
            if st.session_state.get("file") != digest:  # new song: forget the old render
                st.session_state["file"] = digest
                st.session_state.pop("render", None)
            try:
                with st.spinner("Listening... (the first run takes longer)"):
                    card = _analyze(data, suffix, upload.name)
                _analysis_section(card)
                st.divider()
                _speed_section(card, data, suffix, Path(upload.name).stem)
            except RemixLabError as exc:
                st.error(f"Could not process this file: {exc}")
    with tab_keys:
        _compat_section()


main()
