<p align="center">
  <img src="https://raw.githubusercontent.com/SuzumeMCP/.github/main/assets/suzumemcp-banner.png" width="100%" alt="SuzumeMCP" />
</p>

# suzumemcp.github.io

<p align="center"><b>🌐 suzumemcp.github.io — Official site, documentation, and auto-update JSON endpoints</b></p>

<p align="center">
  <a href="https://suzumemcp.dttjp.com">🌐 Official site</a> ・
  <a href="https://suzumemcp.dttjp.com/en/">🇺🇸 English</a> ・
  <a href="https://suzumemcp.dttjp.com/protocol/">📡 Protocol</a> ・
  <a href="https://github.com/SuzumeMCP">♡ GitHub Organization</a> ・
  <a href="https://github.com/SuzumeMCP/suzumemcp/releases">🎁 Releases</a> ・
  <a href="https://github.com/SuzumeMCP/nodes">🧩 Nodes</a> ・
  <a href="https://github.com/SuzumeMCP/consoles">🖥️ Consoles</a>
</p>

<p align="center">
  <b>English</b> ・ <a href="README.ja.md">日本語</a>
</p>

> 🌐 This is the GitHub Pages repository that serves **SuzumeMCP's landing page, documentation site, and auto-update JSON endpoints**.
>
> ✨ *MCP, from any device.*

> 🚧 **SuzumeMCP is self-hosted only.** There is NO official cloud, hosted, or SaaS edition. See the "Self-hosted only" section below and [TRADEMARK.md](https://github.com/SuzumeMCP/.github/blob/main/TRADEMARK.md) for the trademark terms.

- 🏠 Public URL: <https://suzumemcp.dttjp.com>
- 🚀 Deploy: GitHub Actions (`actions/deploy-pages`) serves the **repository root (`/`)** as-is
- 🌸 Custom domain: `suzumemcp.dttjp.com` (written in the `CNAME` file)

## 🗂️ Structure

| Path | Contents |
| :--- | :--- |
| `index.html` | Japanese landing page (links to Server / Nodes / Consoles / Protocol / Install / Errors) |
| `en/index.html` | English landing page |
| `server/index.html`, `en/server/index.html` | SuzumeMCP Server overview: 4 Profiles, `server/docs/` sources, 146 error codes, compatibility summary |
| `nodes/index.html`, `en/nodes/index.html` | Nodes guide: outbound SNP `v0.2.0`, `operations[]`, catalog `registry.json` |
| `consoles/index.html`, `en/consoles/index.html` | Consoles guide: `console-web` vs `console-cli` (`suzumectl`), native app policy |
| `install/index.html`, `en/install/index.html` | Install guide: Releases, APT, RPM, auto-update JSON, pre-release status, self-hosted only |
| `errors/index.html`, `en/errors/index.html` | Error code search page (146 codes, namespace filters, `?code=` / `?q=` deep links) |
| `protocol/index.html` | Japanese Suzume Node Protocol overview page (`/protocol/`) |
| `en/protocol/index.html` | English Suzume Node Protocol overview page (`/en/protocol/`) |
| `update/stable.json` | Auto-update JSON for the stable channel |
| `update/prerelease.json` | Auto-update JSON for the pre-release channel |
| `assets/icon.svg` | Original bird SVG (source artwork; `favicon.svg` adds the background layer to it) |
| `assets/style.css` | Shared stylesheet for all JA/EN pages (light/dark themes, glass panels, responsive) |
| `assets/suzume-bg.js` | Shared cloud background, sparkle effect (`.fx`) and light/dark toggle |
| `assets/errors.js` | Client-side search/filter logic for `/errors/` and `/en/errors/` |
| `assets/errors-data.json` | Machine-generated error catalog (146 codes) read by the Errors pages |
| `favicon.ico` | 48×48 favicon (root) |
| `favicon.svg` | Vector favicon: the existing bird SVG (`assets/icon.svg`) with a pastel background layer, keeping the original bird size, placement and `viewBox` |
| `assets/banner-960.webp`, `assets/banner-1440.webp` | Hero banner in WebP, loaded by every page with `srcset`/`sizes` |
| `assets/banner.png` | Kept only for SNS `og:image` / `twitter:image` compatibility (not loaded on HTML pages) |
| `scripts/build_errors_json.py` | Standard-library generator that parses `server/docs/suzumemcp-errors-draft.md` (or a JSON catalog) into `assets/errors-data.json` |
| `CNAME` | Custom domain `suzumemcp.dttjp.com` |
| `.nojekyll` | Disables Jekyll processing (files are served as-is) |
| `.github/workflows/pages.yml` | Build (best-effort error catalog sync) and deploy to GitHub Pages on push to `main` |
| `.github/workflows/sync-errors.yml` | Daily / manual sync of `assets/errors-data.json` from `SuzumeMCP/server` (downgrade-guarded) |
| `LICENSE` | Apache License 2.0 (verbatim official English text) |
| `NOTICE` | Copyright notice and reference to the trademark policy (`TRADEMARK.md` in `.github`) |
| `README.md` | This file (English) |
| `README.ja.md` | Japanese README (日本語) |

## 📦 Auto-update JSON

- `https://suzumemcp.dttjp.com/update/stable.json` — stable channel
- `https://suzumemcp.dttjp.com/update/prerelease.json` — pre-release channel

The schema follows the release and distribution specification ([`docs/architecture.md`](https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md) §6 and [`CONVENTIONS.md`](https://github.com/SuzumeMCP/.github/blob/main/docs/CONVENTIONS.md) §4). Every `assets.*.url` is a direct GitHub Releases asset link (`releases/download/<tag>/...`); `releases/latest/` is never used. The release workflow writes the files as soon as a Stable or PreRelease is published on `SuzumeMCP/suzumemcp`.

## 🌍 Custom domain DNS setup (Cloudflare)

1. Point the CNAME record for `suzumemcp.dttjp.com` to `suzumemcp.github.io`
2. Enable the Cloudflare proxy (orange cloud)
3. Set SSL/TLS mode to **Full (strict)**
4. In the GitHub repository's Settings → Pages, confirm that the custom domain is Verified

> 📝 For distribution rules other than `suzumemcp.dttjp.com` (`/apt/` is mounted as a Project Page from `SuzumeMCP/apt`, `/rpm/` from `SuzumeMCP/rpm`, and `/apt/pool/*` is a Cloudflare 302 redirect), see §5 of [`SuzumeMCP/suzumemcp/docs/architecture.md`](https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md).

## 🔗 Related repositories

- 🏠 Overview & specs: [`SuzumeMCP/suzumemcp`](https://github.com/SuzumeMCP/suzumemcp)
- 🖥️ Server: [`SuzumeMCP/server`](https://github.com/SuzumeMCP/server)
- 📡 Suzume Node Protocol: [`SuzumeMCP/suzume-node-protocol`](https://github.com/SuzumeMCP/suzume-node-protocol)
- 🧩 Nodes: [`SuzumeMCP/nodes`](https://github.com/SuzumeMCP/nodes)
- 🎛️ Consoles: [`SuzumeMCP/consoles`](https://github.com/SuzumeMCP/consoles)
- 🎁 Releases: [`SuzumeMCP/suzumemcp/releases`](https://github.com/SuzumeMCP/suzumemcp/releases)
---

## 🐦 About SuzumeMCP

**SuzumeMCP** is an open-source, self-hosted MCP (Model Context Protocol) ecosystem — *MCP, from any device.* It brings together a single **Server**, the outbound-only **Suzume Node Protocol** (`v0.2.0`), the administrative **consoles**, and a catalog of **Nodes** that let any device or service join a Server safely.

### 🏠 Repositories

| Repository | Role |
| :--- | :--- |
| [`SuzumeMCP/.github`](https://github.com/SuzumeMCP/.github) | Organization profile and shared community health files (Issue / PR templates, security policy, contribution guide) |
| [`SuzumeMCP/server`](https://github.com/SuzumeMCP/server) | SuzumeMCP Server — Go engine, four Profiles (MCP / Console / API / Board), and the specifications in `docs/` |
| [`SuzumeMCP/suzume-node-protocol`](https://github.com/SuzumeMCP/suzume-node-protocol) | Official Suzume Node Protocol specification and machine-readable schema bundle (`v0.2.0`) |
| [`SuzumeMCP/nodes`](https://github.com/SuzumeMCP/nodes) | Catalog registry of official and community Nodes (`registry.json`) |
| [`SuzumeMCP/consoles`](https://github.com/SuzumeMCP/consoles) | Catalog of the administrative consoles — `console-web` and `console-cli` |
| [`SuzumeMCP/console-web`](https://github.com/SuzumeMCP/console-web) | Administrator WebUI / PWA (Console Profile) |
| [`SuzumeMCP/console-cli`](https://github.com/SuzumeMCP/console-cli) | `suzumectl` — GUI-free administrator CLI with cross-OS builds |
| [`SuzumeMCP/suzumemcp`](https://github.com/SuzumeMCP/suzumemcp) | Umbrella repository: overview, release & distribution architecture, and integrated Stable / PreRelease releases |
| [`SuzumeMCP/suzumemcp.github.io`](https://github.com/SuzumeMCP/suzumemcp.github.io) | Landing page, documentation site, and auto-update JSON (`/update/stable.json`, `/update/prerelease.json`) |
| [`SuzumeMCP/apt`](https://github.com/SuzumeMCP/apt) | APT repository metadata and public key for Debian / Ubuntu (`/apt/`) |
| [`SuzumeMCP/rpm`](https://github.com/SuzumeMCP/rpm) | DNF/RPM repository metadata and public key for Fedora / RHEL (`/rpm/`) |

### 🌐 Distribution & documents

- Official site: <https://suzumemcp.dttjp.com> · Organization: <https://github.com/SuzumeMCP>
- Releases: <https://github.com/SuzumeMCP/suzumemcp/releases>
- Auto-update JSON: `https://suzumemcp.dttjp.com/update/stable.json`, `https://suzumemcp.dttjp.com/update/prerelease.json`
- Package repositories: `https://suzumemcp.dttjp.com/apt/` (APT), `https://suzumemcp.dttjp.com/rpm/` (DNF/RPM)
- Shared conventions: [`REPOSITORY_LAYOUT.md`](https://github.com/SuzumeMCP/.github/blob/main/docs/REPOSITORY_LAYOUT.md) · [`CONVENTIONS.md`](https://github.com/SuzumeMCP/.github/blob/main/docs/CONVENTIONS.md)

### 🤝 Contributing

- [Contributing guide](https://github.com/SuzumeMCP/.github/blob/main/CONTRIBUTING.md) (Apache License 2.0 + DCO sign-off)
- [Support](https://github.com/SuzumeMCP/.github/blob/main/SUPPORT.md) · [Security policy](https://github.com/SuzumeMCP/.github/blob/main/SECURITY.md) · [Code of Conduct](https://github.com/SuzumeMCP/.github/blob/main/CODE_OF_CONDUCT.md)

## 🐤 Self-hosted only

SuzumeMCP is **self-hosted software**. There is **no official cloud, hosted, or managed SaaS edition** of SuzumeMCP, and the SuzumeMCP Organization does not operate or endorse any third-party hosted service that uses the SuzumeMCP name.

- ✅ Running SuzumeMCP on your own servers, modifying it, embedding it in your own products, or offering it to your own customers or employees is welcome under the Apache License 2.0 — including use by reputable companies.
- ⚠️ If you run a service based on SuzumeMCP, do not present it as an official SuzumeMCP service or imply endorsement, partnership, or affiliation.
- 🚫 Under **Apache License 2.0 Section 6**, the "SuzumeMCP" name, wordmark, and logos may not be used in the name, domain, or branding of a hosted service, or in claims of official endorsement / affiliation, without prior written permission. See [TRADEMARK.md](https://github.com/SuzumeMCP/.github/blob/main/TRADEMARK.md) and [NOTICE](NOTICE).

## 📜 License

**Apache License 2.0** — Copyright 2026 SuzumeMCP Contributors. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
