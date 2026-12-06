# Still Soundscapes — Organization Profile & Brand Assets

This repository powers the [`still-soundscapes`](https://github.com/still-soundscapes) GitHub organization profile and stores the adaptive Light/Dark vector artwork and upload-ready PNG brand assets.

## Contents

- [`profile/README.md`](profile/README.md) — Organization homepage rendered at `https://github.com/still-soundscapes`.
- [`REQUIREMENTS.md`](REQUIREMENTS.md) — Reusable high-level specification for agents covering app development (accessibility, Apple HIG, localization, privacy, deployment artifacts) and GitHub organization setup.
- `assets/` — Adaptive Light & Dark SVGs:
  - `org-banner-light.svg` / `org-banner-dark.svg` — Organization hero banner (`1280×360`).
  - `soundscapes-strip-light.svg` / `soundscapes-strip-dark.svg` — Five-soundscape panoramic artwork strip (`1280×260`).
  - `repo-banner-light.svg` / `repo-banner-dark.svg` — Adaptive banner for [`still-soundscapes/still`](https://github.com/still-soundscapes/still) (`1280×280`).
- `brand/` — High-resolution PNGs for GitHub Settings uploads:
  - `org-avatar.png` / `org-avatar-dark.png` — Organization avatar (`1024×1024`).
  - `social-preview-still.png` — Social preview card for `still-soundscapes/still` (`1280×640`).
  - `social-preview-site.png` — Social preview / OpenGraph card for `still-soundscapes.github.io` (`1280×640`).
- `scripts/generate_art.py` — Deterministic Python generator matching Still's palettes and procedural scene geometry (`Sources/Still/SceneArtwork.swift`).

## Regenerating Assets

```bash
python3 scripts/generate_art.py
```

## License

Organization profile artwork and brand assets are copyright © 2026 Still Soundscapes and licensed under the **Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)** license — see [`LICENSE`](LICENSE).
