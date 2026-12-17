# Decisions and open questions

A decision log, so every new working session starts with full context.

## Settled

| # | Topic | Decision |
|---|-------|----------|
| 1 | Goal | First a TikTok channel and a personal tool; maybe a product for others later. |
| 2 | Data | We analyze popular third-party remixes. Non-commercial project. Known risk: muted audio / removed videos on TikTok. Revisit if this ever becomes a product. |
| 3 | Automation | The app produces the remix itself: sped up / slowed, key- and tempo-matched mashups via stems, and a 15–30 s TikTok cut. |
| 3a | Core rule | **No music generation at all.** Only analysis and transformation of existing audio. Generation is capped at text (lyrics, subtitles). No synthetic singing voice; never clone a real artist's voice. |
| 4 | Stack | Python; a DAW is optional for polishing. |
| 5 | Dataset | A table of very popular remixes. Claude drafts a starting list of 100–150; the owner prunes and adds. Code computes everything else. |
| 6 | Remix source | YouTube via `yt-dlp`, downloaded from the owner's Mac (cloud IPs get blocked). TikTok only as a source of ideas. |
| 7 | What we analyze | The music itself: key, harmony, tempo, energy, structure, not just style labels. |
| 8 | "Will people like it" | Mass taste first (learned from popular remixes). Personal taste later. |
| 9 | Popularity metric | Raw view count: we take very popular remixes and ignore video age. |
| 10 | Playlist source | No Spotify. SoundCloud instead (for personal recommendations later; also a rich source of remixes). |
| 11 | Interface | A script / Jupyter notebook first, Streamlit later. |
| 12 | Repo | Public `samulikyaros-ops/remix-lab`. `main` is stable, `dev` is for all work and testing. |
| 13 | Hardware | MacBook Pro 16" 2021, Apple M1 Pro, 32 GB RAM. Everything runs locally (PyTorch on MPS); Colab only as a fallback. |
| 14 | Language | Everything in the repo is in English. |
| 15 | Local LLM | Not needed for now. Music analysis uses small specialized models. Revisit if a task needs one (e.g. describing trends in words). |

## Open questions

None right now. New ones are added here as phases start.

## Next

See [plan.md](plan.md).
