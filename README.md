<p align="center">
  <img src="https://raw.githubusercontent.com/SuzumeMCP/.github/main/assets/suzumemcp-banner.png" width="100%" alt="SuzumeMCP" />
</p>

<h1 align="center">SuzumeMCP</h1>
<p align="center"><b>🌐 suzumemcp.github.io — Official site, documentation, and auto-update JSON endpoints</b></p>

<p align="center">
  <a href="https://suzumemcp.dttjp.com">🌐 Official site</a> ・
  <a href="https://suzumemcp.dttjp.com/en/">🇺🇸 English</a> ・
  <a href="https://suzumemcp.dttjp.com/protocol/">📡 Protocol</a> ・
  <a href="https://github.com/SuzumeMCP">♡ GitHub Organization</a> ・
  <a href="https://github.com/SuzumeMCP/suzumemcp/releases">🎁 Releases</a> ・
  <a href="https://github.com/SuzumeMCP/plugins">🧸 Plugins</a>
</p>

<p align="center">
  <b>English</b> ・ <a href="README.ja.md">日本語</a>
</p>

> 🌐 This is the GitHub Pages repository that serves **SuzumeMCP's landing page, documentation site, and auto-update JSON endpoints**.
>
> ✨ *MCP, from any device.* — First release coming soon ♪

> 🚧 **SuzumeMCP is self-hosted only.** There is NO official cloud, hosted, or SaaS edition. See the "Self-hosted only" section below and [NOTICE](NOTICE) for the trademark terms.

- 🏠 Public URL (planned): <https://suzumemcp.dttjp.com>
- 🚀 Deploy: GitHub Actions (`actions/deploy-pages`) serves the **repository root (`/`)** as-is
- 🌸 Custom domain: `suzumemcp.dttjp.com` (written in the `CNAME` file)

## 🗂️ Structure

| Path | Contents |
| :--- | :--- |
| `index.html` | Japanese landing page (links to Protocol / GitHub Org / Releases / Plugins) |
| `en/index.html` | English landing page |
| `protocol/index.html` | Japanese Suzume Node Protocol overview page (`/protocol/`) |
| `en/protocol/index.html` | English Suzume Node Protocol overview page (`/en/protocol/`) |
| `update/stable.json` | Auto-update JSON for the stable channel (currently a placeholder; no release yet) |
| `update/prerelease.json` | Auto-update JSON for the pre-release channel (currently a placeholder; no release yet) |
| `assets/style.css` | Shared stylesheet for all JA/EN pages |
| `assets/suzume-bg.js` | Shared dreamy cloud background |
| `assets/icon.svg` | Shared icon (also used as the favicon) |
| `assets/banner.png` | Banner for the hero and OGP |
| `CNAME` | Custom domain `suzumemcp.dttjp.com` |
| `.nojekyll` | Disables Jekyll processing (files are served as-is) |
| `.github/workflows/pages.yml` | Workflow that deploys to GitHub Pages on push to `main` |
| `LICENSE` | Apache License 2.0 (verbatim official English text) |
| `NOTICE` | Copyright notice and the Apache 2.0 §6 trademark / no-official-hosted-service notice |
| `README.md` | This file (English) |
| `README.ja.md` | Japanese README (日本語) |

## 📦 Auto-update JSON

- `https://suzumemcp.dttjp.com/update/stable.json` — stable channel
- `https://suzumemcp.dttjp.com/update/prerelease.json` — pre-release channel

The schema follows [§6 of the architecture spec in `SuzumeMCP/suzumemcp`](https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md). Every `assets.*.url` is a direct GitHub Releases asset link (`releases/download/<tag>/...`); `releases/latest/` is never used.

**No release has been published yet, so `update/*.json` are placeholders with `status: "no_release_yet"`.** The release workflow overwrites them with real data when a Stable / PreRelease is published.

## 🌍 Custom domain DNS setup (Cloudflare)

1. Point the CNAME record for `suzumemcp.dttjp.com` to `suzumemcp.github.io`
2. Enable the Cloudflare proxy (orange cloud)
3. Set SSL/TLS mode to **Full (strict)**
4. In the GitHub repository's Settings → Pages, confirm that the custom domain is Verified

> 📝 For distribution rules other than `suzumemcp.dttjp.com` (`/apt/` is mounted as a Project Page from `SuzumeMCP/apt`, `/rpm/` from `SuzumeMCP/rpm`, and `/apt/pool/*` is a Cloudflare 302 redirect), see §5 of `SuzumeMCP/suzumemcp/docs/architecture.md`.

## 🔗 Related links

- 🏠 Overview & specs: <https://github.com/SuzumeMCP/suzumemcp>
- 📡 Suzume Node Protocol: <https://github.com/SuzumeMCP/suzume-node-protocol>
- 📚 Confirmed architecture spec: <https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md>
- 🧸 Plugins: <https://github.com/SuzumeMCP/plugins>
- 🎁 Releases: <https://github.com/SuzumeMCP/suzumemcp/releases>
- [Contributing guide](https://github.com/SuzumeMCP/.github/blob/main/CONTRIBUTING.md) · [Support](https://github.com/SuzumeMCP/.github/blob/main/SUPPORT.md) · [Security](https://github.com/SuzumeMCP/.github/blob/main/SECURITY.md)

## 🐤 Self-hosted only

SuzumeMCP is **self-hosted software**. There is **no official cloud, hosted, or managed SaaS edition** of SuzumeMCP, and the SuzumeMCP Organization does not operate or endorse any third-party hosted service that uses the SuzumeMCP name.

- ✅ Running SuzumeMCP on your own servers, modifying it, embedding it in your own products, or offering it to your own customers or employees is welcome under the Apache License 2.0 — including use by reputable companies.
- ⚠️ If you run a service based on SuzumeMCP, do not present it as an official SuzumeMCP service or imply endorsement, partnership, or affiliation.
- 🚫 Under **Apache License 2.0 Section 6**, the "SuzumeMCP" name, wordmark, and logos may not be used in the name, domain, or branding of a hosted service, or in claims of official endorsement / affiliation, without prior written permission. See [NOTICE](NOTICE).

## 📜 License

**Apache License 2.0** — Copyright 2026 SuzumeMCP Contributors. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
