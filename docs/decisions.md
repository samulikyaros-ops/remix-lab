# Decisions and open questions

A decision log, so every new working session starts with full context.

## Settled

| # | Topic | Decision |
|---|-------|----------|
| 1 | Goal | First a TikTok channel and a personal tool; maybe a product for others later. |
| 2 | Data | We analyze popular third-party remixes. Non-commercial project. Known risk: muted audio / removed videos on TikTok. Revisit if this ever becomes a product. |
| 3 | Automation | The app produces the remix itself: sped up / slowed, key- and tempo-matched mashups via stems, and a 15–30 s TikTok cut. |
| 3a | Core rule | **No music generation at all.** Only analysis and transformation of existing audio. (Lyrics/voice generation: see open question.) |
| 4 | Stack | Python; a DAW is optional for polishing. |
| 5 | Dataset | A table of very popular remixes. Claude drafts a starting list of 100–150; the owner prunes and adds. Code computes everything else. |
| 6 | Remix source | YouTube via `yt-dlp`, downloaded from the owner's Mac (cloud IPs get blocked). TikTok only as a source of ideas. |
| 7 | What we analyze | The music itself: key, harmony, tempo, energy, structure, not just style labels. |
| 8 | "Will people like it" | Mass taste first (learned from popular remixes). Personal taste later. |
| 9 | Popularity metric | Raw view count: we take very popular remixes and ignore video age. |
| 10 | Spotify | Owner has no Spotify, so it is out. Personal recommendations need another playlist source (open). |
| 11 | Interface | A script / Jupyter notebook first, Streamlit later. |
| 12 | Repo | Public `samulikyaros-ops/remix-lab`. `main` is stable, `dev` is for all work and testing. |
| 13 | Hardware | One MacBook Pro (specs pending) + Google Colab for heavy jobs. |
| 14 | Language | Everything in the repo is in English. |

## Open questions

1. **Lyrics / voice generation**: what exactly is allowed? (new lyrics only? a synthetic voice singing them? never cloning a real artist's voice?)
2. **Mac specs**: chip (Intel / M1–M4), RAM, free disk. Decides what runs locally vs on Colab.
3. **Local model**: which local model does the owner have in mind, and for what?
4. **Playlist source for personal recommendations** (later phase): Apple Music, YouTube Music, local files?

## Next

Once the open questions are closed: an implementation plan by phase in `docs/plan.md`.
