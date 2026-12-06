# Agent Requirements — GitHub Organization Visual & Technical Setup

This document specifies the technical, visual, and operational requirements for an autonomous agent decorating a GitHub organization to match the quality bar of [`still-soundscapes`](https://github.com/still-soundscapes).

---

## 1. Deliverables & Architecture

A complete organization setup consists of four coordinated layers:

1. **Organization Profile Repository (`<org>/.github`)**
   - Public repository containing `profile/README.md` (rendered automatically at `https://github.com/<org>`).
   - Stores Light & Dark adaptive SVGs (`assets/`), upload-ready PNGs (`brand/`), a deterministic asset generator (`scripts/`), documentation (`README.md`, `REQUIREMENTS.md`), and an explicit `LICENSE`.
2. **Organization & Repository Metadata**
   - Organization display `name`, concise `description`, and `blog` (website URL) configured via `PATCH /orgs/<org>`.
   - Repository `homepage` URLs and relevant discovery topics configured via `gh repo edit`.
3. **Primary Repository README Decoration (`<org>/<repo>`)**
   - Self-contained adaptive Light/Dark hero banner stored inside the target repo (e.g. `docs/art/repo-banner-{light,dark}.svg`) and embedded via `<picture>` at the top of `README.md`.
4. **Public Website Social Cards (`<org>.github.io`)**
   - `1280×640` OpenGraph / Twitter Card image hosted on the site (`og-image.png`) and wired into every public HTML page (`index.html`, `support.html`, `privacy.html`, etc.).

---

## 2. Visual & Brand Fidelity Requirements

- **Derive from the product's real tokens:** Extract exact Light and Dark surface colors, scene/feature accents, typography, and geometric motifs directly from the app or site source code. Do not introduce generic stock icons, unrelated gradients, or clashing typography.
- **Design for GitHub's actual page surfaces:**
  - Light artwork sits on GitHub Light (`#ffffff`): use a warm/tinted card surface with rounded corners and a subtle `1px` border so the banner frames cleanly instead of floating edge-less.
  - Dark artwork sits on GitHub Dark (`#0d1117`): use a softly lifted dark surface with a subtle border (`~10%` white opacity or matched slate stroke).
- **Editorial restraint:** Keep copy brief, calm, and consistent with the project's voice. Avoid noisy badges, walls of shields.io pills, or cluttered visual effects.
- **Optical balance & safe margins:**
  - Never let decorative nodes, rings, or strokes clip awkwardly against banner edges unless intentionally cropped as sweeping background arcs.
  - Size pill containers to match their text length so icon-to-label spacing stays optically even across cards.

---

## 3. Asset Specification

| Asset | Format | Dimensions | Location | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| Org hero banner (Light & Dark) | SVG | `1280×360` | `.github/assets/org-banner-{light,dark}.svg` | Top hero on `https://github.com/<org>` |
| Feature/scene showcase strip (Light & Dark) | SVG | `1280×260` | `.github/assets/soundscapes-strip-{light,dark}.svg` | Visual overview on org profile |
| Repo README banner (Light & Dark) | SVG | `1280×280` | `<repo>/docs/art/repo-banner-{light,dark}.svg` | Self-contained hero in main repo `README.md` |
| Org avatar (Light + optional Dark) | PNG | `1024×1024` | `.github/brand/org-avatar*.png` | Manual upload in Org Profile Settings |
| Repo social preview cards | PNG | `1280×640` | `.github/brand/social-preview-*.png` | Manual upload in Repo Settings → Social preview |
| Website OpenGraph card | PNG | `1280×640` | `<org>.github.io/og-image.png` | `og:image` / `twitter:image` for external link sharing |

- **Avatar safe zone:** Keep core emblem elements well inside the central ~76–80% of the `1024×1024` canvas so the mark stays intact and legible in both rounded-square headers and small `24px` circular/square badges.
- **Social preview safe zone:** Keep all text and inner cards inside at least `40–72px` margins on `1280×640` cards so social platforms cropping slightly never clip copy.

---

## 4. GitHub Rendering & SVG Constraints

Agents must account for GitHub's exact Markdown and image-proxy behavior:

1. **Absolute URLs in `.github/profile/README.md`:**
   - Always reference images in `profile/README.md` via `https://raw.githubusercontent.com/<org>/.github/main/assets/...` rather than relative `../assets/...` paths. GitHub's organization overview page can fail to resolve parent-relative paths from `profile/README.md`.
   - Inside regular repositories (`<org>/<repo>/README.md`), repository-relative paths (`docs/art/...`) are preferred so forks and branches stay self-contained.
2. **Adaptive Light/Dark `<picture>` markup:**
   ```html
   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="...dark.svg" />
     <source media="(prefers-color-scheme: light)" srcset="...light.svg" />
     <img alt="Descriptive accessible text" src="...light.svg" width="100%" />
   </picture>
   ```
3. **Strict SVG CSP compliance:**
   - GitHub serves SVGs inside `<img>` via Camo with `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; sandbox`.
   - Never use `<script>`, external `@import` fonts, or external `<image href>` links inside SVGs.
   - Use standard cross-platform font stacks (`Georgia, 'New York', 'Iowan Old Style', 'Times New Roman', serif` and `-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Helvetica, Arial, sans-serif`) with generous horizontal breathing room so cross-OS font metric variance never causes clipping.
   - For soft luminous glows, prefer `<radialGradient>` fading smoothly to `stop-opacity="0"` instead of stacking an unblurred circle over a blurred disc (`feGaussianBlur` + `feMerge`), which can leave a visible circular halo rim.
   - Include `role="img"` and `aria-label="..."` on every `<svg>`.

---

## 5. Deterministic Generation & Visual QA Loop

1. **Reproducible script:** Generate all SVGs and PNGs from a single deterministic script (e.g. `scripts/generate_art.py` using Python stdlib) so future palette or copy updates are a one-command rebuild.
2. **Real browser rasterization:** Render SVGs to PNGs using a real browser engine (e.g. headless Chrome with `--headless=new --default-background-color=00000000 --window-size=W,H`) so typography, gradients, and clipping match browser rendering accurately.
3. **Mandatory visual inspection:** Visually open and inspect **every generated PNG** (including rendered previews of every Light and Dark SVG) before pushing. Specifically check for:
   - Hard glow edges or filter artifacts
   - Elements crowding or touching card borders
   - Text alignment, contrast, and pill spacing
   - Accurate fidelity against the app's real screenshots/icons
4. **Clean repository state:** Ignore scratch render previews (`.previews/`, `.DS_Store`, `__pycache__/`) in `.gitignore`.

---

## 6. Website Social Card Requirements (`<org>.github.io`)

Every public page (`index.html`, `support.html`, `privacy.html`, etc.) should include:
- `<link rel="canonical" href="https://<domain>/<page>">`
- `<link rel="icon" type="image/png" href="icon.png">` and `<link rel="apple-touch-icon" href="icon.png">`
- OpenGraph tags: `og:type`, `og:site_name`, `og:url`, `og:title`, `og:description`, `og:image` (absolute `https://` URL), `og:image:width` (`1280`), `og:image:height` (`640`), `og:image:alt`
- Twitter Card tags: `twitter:card` (`summary_large_image`), `twitter:title`, `twitter:description`, `twitter:image` (absolute `https://` URL), `twitter:image:alt`

---

## 7. Git Hygiene & API vs. Manual Boundaries

- **Do not disturb dirty local clones:** Before pushing to an existing remote repo (`<org>/<repo>` or `<org>.github.io`), compare the remote state against any local directory. If the local directory has unrelated uncommitted work or diverged history, apply the targeted commit via a clean temporary shallow clone (`--depth 1`) and also sync the edited files to the local workspace so local and remote stay consistent.
- **Automate via `gh` / GitHub API:**
  - Create `<org>/.github` and push profile + artwork.
  - Update org `name`, `description`, `blog` via `gh api --method PATCH orgs/<org>`.
  - Update repo `homepage` and topics via `gh repo edit`.
- **Hand off UI-only uploads cleanly:** GitHub's API does not support uploading organization avatars or repository social preview images. Always deliver exact local paths to the generated PNGs alongside direct GitHub Settings URLs:
  - Org avatar: `https://github.com/organizations/<org>/settings/profile`
  - Repo social preview: `https://github.com/<org>/<repo>/settings`

---

## 8. Licensing Separation

- **Code repositories** keep their chosen software license (e.g. `AGPL-3.0`, `MIT`, `Apache-2.0`).
- **Website & brand-asset repositories** (`<org>.github.io`, `<org>/.github`) should carry an explicit non-code content/brand license rather than staying unlicensed.
  - Recommend **`CC BY-NC-ND 4.0`** when the maintainer wants press/users able to share pages and artwork non-commercially with attribution while blocking commercial reuse and modified lookalike clones (or **All Rights Reserved** / a split HTML-code + brand-assets notice if stricter control is desired).
  - Always fetch and commit the **complete verbatim legal text** (e.g. `https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode.txt`) as `LICENSE` — never paraphrase or truncate license text — and document the license briefly in `README.md`.

---

## 9. Verification Checklist (Must Pass Before Completion)

- [ ] Every SVG and PNG has been visually inspected in both Light and Dark variants.
- [ ] `https://raw.githubusercontent.com/<org>/.github/main/assets/...` URLs return `HTTP 200` with `content-type: image/svg+xml`.
- [ ] `<org>/<repo>` README banner SVGs return `HTTP 200` and render cleanly.
- [ ] `<org>.github.io/og-image.png` returns `HTTP 200` (`image/png`) and GitHub Pages build succeeds or is triggered cleanly.
- [ ] Org metadata (`name`, `description`, `blog`) and repo `homepage`/topics are set.
- [ ] Official verbatim `LICENSE` file and `README.md` license notice are present on both `<org>.github.io` and `<org>/.github`.
- [ ] User is given clickable paths for the avatar/social-preview PNGs and direct GitHub Settings links for the manual UI uploads.
