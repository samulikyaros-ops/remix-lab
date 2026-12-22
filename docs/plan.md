# Implementation plan

Each phase ends with something usable. Work happens on `dev`; `main` is updated when a phase is stable.

## Phase 1: single-track analyzer + speed renders (in progress)

- [x] Camelot wheel: key parsing, compatibility, smallest transposition to fit another key.
- [x] Key detection (chroma + Krumhansl-Kessler profiles), with confidence and runners-up.
- [x] Tempo (librosa beat tracker, refined by regression over all beats).
- [x] Sped up / slowed render (tape-style: tempo and pitch together), whole-semitone options that stay in key.
- [x] CLI: `remixlab analyze | speed | compat`; tests on synthetic signals.
- [x] Browser UI (Streamlit): drop a song, see BPM/key, render and download sped-up/slowed; key matcher. Double-click launcher for macOS.
- [ ] Check accuracy on 10–20 real songs on the Mac against known BPM/key (e.g. from tunebat or DJ software).
- [ ] Optional better backends: beat_this for beats/downbeats, Essentia for key.

## Phase 2: structure and the TikTok cut

- Sections (intro / verse / chorus / drop) via all-in-one-infer or SongFormer.
- Hook finder: the most repeated, loudest section, snapped to downbeats.
- Export the best 15–30 s, cut on a bar boundary with short fades.

## Phase 3: stems and mashups

- Stems with htdemucs (demucs-infer / audio-separator), running on the M1 Pro GPU (MPS).
- Mashup: vocals of A over the instrumental of B. Pick the key shift with `best_shift`, match tempo with python-stretch, align on downbeats.
- Rank candidate pairs from a local library by key compatibility and tempo distance.

## Phase 4: popular-remix dataset

- Claude drafts 100–150 very popular remixes (YouTube / SoundCloud) with their originals; the owner prunes.
- `yt-dlp` on the Mac fetches metadata (views) and audio into `data/` (never committed).
- Analyze original vs remix: speed factor, key change, tempo, style; summarize the patterns as numbers and rules.

## Phase 5: "will people like it" (mass taste)

- Embeddings (Essentia Discogs-EffNet, CLAP) + the Phase 4 features.
- A small model scoring a candidate remix against what popular remixes look like.

## Phase 6: lyrics

- Transcribe vocals (Whisper on the Mac) for TikTok subtitles. Text generation only, never voice.

## Later

- Personal recommendations from SoundCloud likes and playlists.
