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

## Setup on macOS

```bash
brew install uv ffmpeg
git clone -b dev https://github.com/samulikyaros-ops/remix-lab.git
cd remix-lab
uv venv && uv pip install -e ".[dev]"
```

## Usage

**The easy way:** in Finder open the `remix-lab` folder and double-click **`Start remix-lab.command`**. A Terminal window opens (keep it open) and the app appears in your browser. It also pulls the latest version each time. Close the Terminal window to stop it.

Tip: drag `Start remix-lab.command` to the right side of the Dock for one-click start.

**From Terminal:**

```bash
.venv/bin/remixlab analyze song.mp3              # BPM, key, Camelot, speed options
.venv/bin/remixlab speed song.mp3 --semitones 3  # sped up, stays in key
.venv/bin/remixlab compat Am F#                  # can these two keys be mashed up?
.venv/bin/python -m pytest -q                    # run the tests
```

## Plan

See [docs/plan.md](docs/plan.md).
