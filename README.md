# remix-lab

A tool that analyzes well-known songs and viral remixes, and turns existing tracks into remixes and mashups for TikTok.

**Status:** design phase. Decisions and open questions: [docs/decisions.md](docs/decisions.md). Tooling research: [docs/research.md](docs/research.md).

## Core rule

**We never generate music.** The app only analyzes and transforms existing audio (tempo, pitch, key alignment, stems, cuts).

## The idea

1. **Analyzer**: give it a song, get its BPM, key (Camelot), chords, structure and hook.
2. **Research**: a dataset of very popular remixes from YouTube shows what they have in common musically (tempo change, key, style, structure).
3. **Remixer**: the app itself renders sped-up / slowed versions and key- and tempo-matched mashups, and cuts the best 15–30 s for TikTok.
4. **Recommendations** (later): tracks a listener will like.

## Branches

- `main`: stable.
- `dev`: all work and testing happens here.

## Stack (tentative)

Python on macOS, Jupyter, `yt-dlp`, beat_this, Essentia / librosa, Demucs or audio-separator for stems, python-stretch for time/pitch, later Streamlit.
