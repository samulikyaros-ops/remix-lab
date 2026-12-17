# Research: tooling and constraints (as of 2026-12-17)

Collected from the web. "Unverified" means the fact could not be confirmed from a primary source.

## Spotify Web API (currently out of scope: owner has no Spotify)

- Since 2024-11-27, new apps cannot use audio-features, audio-analysis, recommendations, related-artists or the 30 s `preview_url`. No sign of a reversal.
- Since Feb 2026 the app owner needs **Spotify Premium**; max 5 users. Since 2026-12-08 this is called the **Personal tier**.
- Reading your own playlists and saved tracks still works.
- **Takeaway:** at most a source of track lists and metadata. All audio features and recommendations are computed by us.

## Beat, tempo, key, chords, structure

- **beat_this** (CPJKU, MIT): beats and downbeats, state of the art, fine on CPU. Recommended.
- **Essentia** (AGPL): key (edma/bgate profiles suit EDM), BPM, loudness. `essentia-tensorflow` wheels are reliable only on Linux/macOS.
- **librosa**: easy, for chroma, onsets, basic analysis.
- **Structure** (verse/chorus/drop): `all-in-one-infer` or SongFormer. Heavy; run on Colab.
- **Chords**: `chord-extractor` (Chordino) or `lv-chordia`. Nothing ideal.
- **madmom** from PyPI breaks with NumPy 2; avoid depending on it.

## Source separation

- **Demucs** (htdemucs): original repo archived; use `demucs-infer` or `audio-separator`. Roughly 1.5–2 min per 3-minute song on a modern CPU.
- **BS-/Mel-RoFormer** via `audio-separator`: cleanest vocals, slower; use Colab.

## Embeddings for similarity and "will people like it"

| Model | License | CPU |
|---|---|---|
| LAION CLAP | Apache-2.0 | OK |
| Essentia Discogs-EffNet | CC BY-NC-SA | very light |
| MERT | CC-BY-NC (unverified) | 95M OK |
| MuQ | weights CC-BY-NC | slow |
| OMAR-RQ | CC BY-NC-SA | medium |

The project is non-commercial, so NC licenses are fine. Start with Discogs-EffNet + CLAP and a small classifier on top.

## yt-dlp

- YouTube needs the **Deno** JS runtime and `pip install "yt-dlp[default]"`.
- PO tokens or cookies may be needed; cloud IPs (Colab) often get blocked, so download from the Mac.
- Metadata only (`view_count`): `--skip-download -J`, reliable. Update often.

## Tempo, pitch, harmonic mixing

- Camelot compatibility: our own module (~30 lines).
- Time/pitch: `python-stretch` (Signalsmith, fast), `pyrubberband` (quality, needs the `rubberband` binary).
- A classic "sped up" is plain resampling (tempo and pitch rise together); no stretcher needed.
