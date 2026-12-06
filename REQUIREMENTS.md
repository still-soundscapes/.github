# Agent Requirements — Organization, Product & Deployment Standards

This document captures the high-level engineering, visual, accessibility, platform, and release requirements for autonomous agents building an application and GitHub organization to the standards followed by [`still-soundscapes`](https://github.com/still-soundscapes).

---

## Part I — Application Development, Accessibility & Apple Platform Standards

### 1. Apple Human Interface Guidelines (HIG) & Native Craft
- **Native-first multi-platform architecture:** Build with native platform frameworks (e.g. shared SwiftUI across iPhone, iPad, and macOS) using adaptive layouts for narrow portrait phones, landscape tablets (two-column where appropriate), and resizable desktop windows.
- **Adaptive appearance & icons:**
  - Author dedicated **Light** and **Dark** color palettes (plus an adaptive `LaunchBackground` colorset) rather than relying on naive color inversion.
  - Ship all required Apple icon appearances: **Light**, **Dark**, and **Tinted** (`AppIcon.appiconset`).
- **System ecosystem integration:**
  - Support native OS surfaces where relevant: `AppIntents` (Shortcuts & Focus automations), iOS 18+ `ControlWidget` (Control Center & Lock Screen controls), `MPNowPlayingInfoCenter` / `MPRemoteCommandCenter` (Lock Screen controls & rendered `MPMediaItemArtwork`), and AirPlay 2 route picking.
  - Follow App Store automated validation rules (e.g. avoid trademarked names like "Siri" inside `AppIntent` descriptions to prevent `ITMS-90626` rejections).
- **Predictable audio & lifecycle behavior:**
  - Never autoplay on app launch or state restoration.
  - Pause cleanly on OS audio interruptions, headphone disconnects (`oldDeviceUnavailable`), and desktop output-device switches; resume only when OS interruption options permit and prior playing intent was active.
  - Guard user comfort with conservative defaults and soft-start protection when headphones start at high system volume; avoid medical or guaranteed-hearing-safety claims.

### 2. Accessibility (WCAG & Apple Assistive Technologies)
- **Color contrast & Increased Contrast:**
  - Design palettes to meet or exceed WCAG AA/AAA contrast ratios in both Light Mode (`≥5:1`) and Dark Mode (`≥8:1` on primary controls).
  - Observe `@Environment(\.colorSchemeContrast)` and strengthen dividers, slider tracks, and secondary ink when **Increase Contrast** is enabled.
- **Reduce Motion & power-aware animation:**
  - Observe `@Environment(\.accessibilityReduceMotion)` and freeze decorative/ambient Canvas animations when Reduce Motion is enabled.
  - Also pause animations whenever playback is paused or `scenePhase != .active`.
- **VoiceOver & semantic structure:**
  - Mark section headings with `.accessibilityAddTraits(.isHeader)` and active items with `.isSelected`.
  - Group composite headers/rows with `.accessibilityElement(children: .combine)` and hide purely decorative artwork with `.accessibilityHidden(true)`.
  - Provide custom controls (such as authored sliders) with native `.accessibilityRepresentation` exposing localized labels, actionable hints, and spoken values (e.g. percentage).
- **Dynamic Type & keyboard navigation:**
  - Keep layouts scrollable and resilient at large Accessibility text sizes; support keyboard shortcuts on macOS/iPadOS.
- **Honest verification boundaries:** Automated UI and accessibility-trait checks are required, but never claim full VoiceOver or hardware certification from simulator/unit tests alone.

### 3. Localization & Internationalization
- Manage all user-facing strings (UI copy, accessibility labels/hints, control descriptors, timers, and formatted values) through a modern Xcode String Catalog (`Localizable.xcstrings`) using `String(localized:)`.
- Localize into target international languages (e.g. 10-language coverage) and verify layouts do not truncate or clip longer translations.

### 4. Privacy, Offline Architecture & Real-Time Engineering
- **Privacy by design:** Prefer zero accounts, zero analytics, zero advertising SDKs, and zero network requests when the product does not strictly require them.
- **Apple Privacy Manifest:** Include an accurate `PrivacyInfo.xcprivacy` declaring exact required-reason API usage and matching the App Store "Data Not Collected" disclosure.
- **Real-time safety & battery efficiency (for audio/media apps):**
  - Keep real-time render callbacks strictly lock-free and allocation-free (preallocated DSP/RNG state, bounded voice counts, SPSC atomic queues from main/control thread).
  - Negotiate the hardware's native sample rate instead of forcing a fixed rate; smooth all parameter changes and fades to eliminate clicks/splices.
  - Optimize overnight/locked-screen wakeups and CPU duty cycle; keep timer countdowns sample-accurate rather than dependent on UI timer ticks.

### 5. Reproducible Builds, Entitlements & Silent Automated Testing
- **Text-generated project hygiene:** Keep project generation scriptable/deterministic (e.g. `generate_project.py`) and separate basic unsigned/personal-team builds from restricted-entitlement builds (e.g. `--spatial-capabilities` for Personalized Spatial Audio and Head Pose).
- **Silent offline regression suite:** Provide fast, silent CLI test runners (`test.sh`, DSP unit tests, UI snapshot/accessibility tests, signing/entitlement verification scripts) that run without disturbing developer audio or requiring physical hardware.
- **Clear documentation split:**
  - Keep end-user copy clean and jargon-free on the public website (`<org>.github.io`).
  - Keep engineering deep dives (architecture, power engineering, signing & verification) in Markdown under `docs/` inside the app repository (with a `docs/README.md` index) rather than a separate GitHub Wiki repo.

### 6. Deployment & App Store Artifacts
Every shippable release should produce a complete, versioned deployment kit:
- **App Store Connect & TestFlight kit (`docs/APP-STORE.md`):**
  - Character-checked metadata: App Name (`≤30` chars), Subtitle (`≤30` chars), Promotional Text (`≤170` chars), Keywords (`≤100` chars), Description, Primary Category, Age Rating, Pricing, Marketing/Support/Privacy URLs, and clear **App Review Notes** explaining background modes and restricted entitlements.
- **Store-ready screenshots (`docs/appstore-screenshots/`):**
  - Exact Apple-required device dimensions (e.g. iPhone 6.9" `1320×2868`, iPhone 6.3", iPad 13" `2064×2752`) exported with **no alpha channel (`hasAlpha: no`)** as required by App Store Connect.
  - Separate clean Light & Dark documentation screenshots (`docs/screenshots/`) for `README.md` and the public website.
- **Compliance pages live before submission:** Working HTTPS `privacy.html` and `support.html` published on `<org>.github.io`.
- **Clean release licensing:** Clear `LICENSE` in the app repo (e.g. `AGPL-3.0`) paired with an explicit README statement clarifying official App Store distribution under Apple's Standard EULA and contributor terms.

---

## Part II — GitHub Organization, Brand Artwork & Web Presence

### 7. Organization Deliverables & Architecture
A fully decorated GitHub organization consists of four coordinated layers:

1. **Organization Profile Repository (`<org>/.github`)**
   - Public repository containing `profile/README.md` (rendered automatically at `https://github.com/<org>`).
   - Stores Light & Dark adaptive SVGs (`assets/`), upload-ready PNGs (`brand/`), a deterministic asset generator (`scripts/`), documentation (`README.md`, `REQUIREMENTS.md`), and an explicit `LICENSE`.
2. **Organization & Repository Metadata**
   - Organization display `name`, concise `description`, and `blog` (website URL) configured via `PATCH /orgs/<org>`.
   - Repository `homepage` URLs and discovery topics configured via `gh repo edit`.
3. **Primary Repository README Decoration (`<org>/<repo>`)**
   - Self-contained adaptive Light/Dark hero banner stored inside the target repo (`docs/art/repo-banner-{light,dark}.svg`) and embedded via `<picture>` at the top of `README.md`.
4. **Public Website Social Cards (`<org>.github.io`)**
   - `1280×640` OpenGraph / Twitter Card image hosted on the site (`og-image.png`) and wired into every public HTML page (`index.html`, `support.html`, `privacy.html`, etc.).

### 8. Brand Visual Fidelity & Asset Dimensions
- **Derive from real product tokens:** Extract exact Light and Dark surface colors, scene/feature accents, typography, and vector motifs directly from the app or website source code.
- **Frame for GitHub's backgrounds:** Design Light cards against GitHub Light (`#ffffff`) and Dark cards against GitHub Dark (`#0d1117`) using rounded containers and subtle `1px` borders.
- **Optical balance & safe zones:** Keep avatar elements inside the central ~76–80% safe zone (`1024×1024`) for both rounded-square headers and `24px` badges; keep `1280×640` social preview copy inside `≥40–72px` margins; size pill widths to match label length.

| Asset | Format | Dimensions | Location | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| Org hero banner (Light & Dark) | SVG | `1280×360` | `.github/assets/org-banner-{light,dark}.svg` | Top hero on `https://github.com/<org>` |
| Feature/scene showcase strip (Light & Dark) | SVG | `1280×260` | `.github/assets/soundscapes-strip-{light,dark}.svg` | Visual overview on org profile |
| Repo README banner (Light & Dark) | SVG | `1280×280` | `<repo>/docs/art/repo-banner-{light,dark}.svg` | Self-contained hero in main repo `README.md` |
| Org avatar (Light + optional Dark) | PNG | `1024×1024` | `.github/brand/org-avatar*.png` | Manual upload in Org Profile Settings |
| Repo social preview cards | PNG | `1280×640` | `.github/brand/social-preview-*.png` | Manual upload in Repo Settings → Social preview |
| Website OpenGraph card | PNG | `1280×640` | `<org>.github.io/og-image.png` | `og:image` / `twitter:image` for external sharing |

### 9. GitHub Rendering, SVG CSP & Deterministic Visual QA
1. **Absolute URLs in `.github/profile/README.md`:** Reference images via `https://raw.githubusercontent.com/<org>/.github/main/assets/...` (parent-relative `../assets/...` paths can break on the organization overview page). Inside standard repos (`<org>/<repo>/README.md`), use repo-relative paths (`docs/art/...`).
2. **Adaptive Light/Dark `<picture>` markup:**
   ```html
   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="...dark.svg" />
     <source media="(prefers-color-scheme: light)" srcset="...light.svg" />
     <img alt="Descriptive accessible text" src="...light.svg" width="100%" />
   </picture>
   ```
3. **Strict SVG CSP compliance:** GitHub proxies SVGs with `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; sandbox`.
   - No `<script>`, external `@import` fonts, or external `<image href>` references.
   - Use cross-platform system font stacks with generous horizontal padding.
   - Use smooth `<radialGradient>` fades (`stop-opacity="0"`) for luminous glows rather than `feGaussianBlur` + `feMerge` discs that leave visible halo rims.
   - Include `role="img"` and `aria-label="..."` on every `<svg>`.
4. **Reproducible generation & mandatory visual inspection:**
   - Generate all assets from a deterministic stdlib script (`scripts/generate_art.py`) and rasterize via a real headless browser (`--headless=new --default-background-color=00000000`).
   - Open and visually inspect **every generated PNG** (including rendered previews of every Light and Dark SVG) before pushing, fixing any clipping, crowding, glow rim, or alignment issues.
   - Ignore transient preview renders (`.previews/`, `.DS_Store`, `__pycache__/`) in `.gitignore`.

### 10. Website Social Card Metadata (`<org>.github.io`)
Include on every public page (`index.html`, `support.html`, `privacy.html`):
- `<link rel="canonical" href="https://<domain>/<page>">`
- `<link rel="icon" type="image/png" href="icon.png">` and `<link rel="apple-touch-icon" href="icon.png">`
- OpenGraph: `og:type`, `og:site_name`, `og:url`, `og:title`, `og:description`, `og:image` (absolute `https://` URL), `og:image:width` (`1280`), `og:image:height` (`640`), `og:image:alt`
- Twitter Card: `twitter:card` (`summary_large_image`), `twitter:title`, `twitter:description`, `twitter:image` (absolute `https://` URL), `twitter:image:alt`

### 11. Git Hygiene, API vs. Manual Boundaries & Licensing
- **Protect local working trees:** Compare local directories against remotes before pushing. If a local repo has unrelated uncommitted changes or diverged history, push clean targeted commits via a temporary shallow clone (`--depth 1`) and keep local files synced.
- **Automate everything the API supports:** Repo creation, profile/README/website pushes, `PATCH /orgs/<org>` (`name`, `description`, `blog`), and `gh repo edit` (`homepage`, topics).
- **Hand off UI-only GitHub uploads cleanly:** Deliver exact local PNG paths and direct Settings URLs for:
  - Org avatar: `https://github.com/organizations/<org>/settings/profile`
  - Repo social preview: `https://github.com/<org>/<repo>/settings`
- **Explicit non-code licensing:** Protect website copy, screenshots, and brand assets (`<org>.github.io` and `<org>/.github`) with an explicit license such as **CC BY-NC-ND 4.0** (using the **complete verbatim legal text** in `LICENSE`, never paraphrased) plus a `## License` section in `README.md`.

---

## Part III — Final Verification Checklist

### Application & Release
- [ ] Light, Dark, and Increased Contrast palettes verified; Reduce Motion pauses animations; VoiceOver labels/hints/traits and Dynamic Type scrolling are in place.
- [ ] All user-facing strings localized via `Localizable.xcstrings`; Light, Dark, and Tinted app icons present.
- [ ] `PrivacyInfo.xcprivacy` matches actual API usage and App Store privacy disclosures.
- [ ] Silent offline tests (unit/DSP, UI, signing/entitlements) pass and Xcode project generation is reproducible.
- [ ] `docs/APP-STORE.md` metadata is character-checked and App Store screenshots have exact required dimensions with `hasAlpha: no`.
- [ ] Public `privacy.html` and `support.html` are live over HTTPS before App Store submission.

### Organization, Artwork & Web Presence
- [ ] Every Light and Dark SVG and PNG has been visually inspected for contrast, spacing, glows, and safe zones.
- [ ] Live `raw.githubusercontent.com` URLs for `.github/assets/*.svg` and `<repo>/docs/art/*.svg` return `HTTP 200` (`image/svg+xml`).
- [ ] `<org>.github.io/og-image.png` returns `HTTP 200` (`image/png`) and GitHub Pages build succeeds.
- [ ] Org metadata (`name`, `description`, `blog`) and repo `homepage`/topics are set.
- [ ] Verbatim `LICENSE` files and `README.md` license notices are committed on app, website, and `.github` repos.
- [ ] User receives clickable file paths and direct GitHub Settings links for manual org avatar and repo social preview uploads.
