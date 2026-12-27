<p align="center">
  <img src="https://raw.githubusercontent.com/SuzumeMCP/.github/main/assets/suzumemcp-banner.png" width="100%" alt="SuzumeMCP" />
</p>

<h1 align="center">SuzumeMCP</h1>
<p align="center"><b>🌐 suzumemcp.github.io — 公式サイト・ドキュメント・自動更新 JSON エンドポイント</b></p>

<p align="center">
  <a href="https://suzumemcp.dttjp.com">🌐 公式サイト</a> ・
  <a href="https://github.com/SuzumeMCP">♡ GitHub Organization</a> ・
  <a href="https://github.com/SuzumeMCP/suzumemcp/releases">🎁 Releases</a> ・
  <a href="https://github.com/SuzumeMCP/plugins">🧸 Plugins</a>
</p>

> 🌐 **SuzumeMCP の LP・ドキュメントサイト・自動更新 JSON エンドポイント** を配信する GitHub Pages リポジトリです。
>
> ✨ *MCP を、どの端末からでも。* — ただいま初回リリースの準備中だよ ♪

- 🏠 公開 URL（予定）: <https://suzumemcp.dttjp.com>
- 🚀 デプロイ: GitHub Actions（`actions/deploy-pages`）で **リポジトリ直下（`/`）** をそのまま配信
- 🌸 カスタムドメイン: `suzumemcp.dttjp.com`（`CNAME` ファイルに記載）

## 🗂️ 構成

| パス | 内容 |
| :--- | :--- |
| `index.html` | ランディングページ（GitHub Org / Releases / Plugins へのリンク） |
| `update/stable.json` | 安定版チャンネルの自動更新 JSON（現在は未リリースのプレースホルダー） |
| `update/prerelease.json` | 準安定版チャンネルの自動更新 JSON（現在は未リリースのプレースホルダー） |
| `assets/suzume-bg.js` | 共通のゆめかわ雲背景 |
| `assets/icon.svg` | 共通アイコン（favicon 兼用） |
| `assets/banner.png` | ヒーロー・OGP 用バナー |
| `CNAME` | カスタムドメイン `suzumemcp.dttjp.com` |
| `.nojekyll` | Jekyll の処理を無効化（ファイルをそのまま配信） |
| `.github/workflows/pages.yml` | `main` への push で GitHub Pages にデプロイするワークフロー |

## 📦 自動更新 JSON

- `https://suzumemcp.dttjp.com/update/stable.json` — 安定版チャンネル
- `https://suzumemcp.dttjp.com/update/prerelease.json` — 準安定版チャンネル

スキーマは [`SuzumeMCP/suzumemcp` のアーキテクチャ仕様 §6](https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md) に準拠します。`assets.*.url` はすべて GitHub Releases のアセット直リンク（`releases/download/<tag>/...`）とし、`releases/latest/` は使いません。

**現在はまだリリースが公開されていないため、`update/*.json` は `status: "no_release_yet"` のプレースホルダーです。** Stable / PreRelease の公開時にリリースワークフローが実データで上書きします。

## 🌍 カスタムドメインの DNS 設定（Cloudflare）

1. `suzumemcp.dttjp.com` の CNAME レコードを `suzumemcp.github.io` に向ける
2. Cloudflare プロキシ（オレンジ雲）を有効化
3. SSL/TLS モードを **Full (strict)** に設定
4. GitHub リポジトリの Settings → Pages で Custom domain が Verified になることを確認

> 📝 `suzumemcp.dttjp.com` 以外の配信ルール（`/apt/` は `SuzumeMCP/apt`、`/rpm/` は `SuzumeMCP/rpm` を Project Pages としてマウント、`/apt/pool/*` は Cloudflare 302 リダイレクト）は `SuzumeMCP/suzumemcp/docs/architecture.md` の §5 を参照してください。

## 🔗 関連リンク

- 🏠 総括・仕様: <https://github.com/SuzumeMCP/suzumemcp>
- 📚 アーキテクチャ確定仕様: <https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md>
- 🧸 プラグイン: <https://github.com/SuzumeMCP/plugins>
- 🎁 リリース: <https://github.com/SuzumeMCP/suzumemcp/releases>
- [コントリビューションガイド](https://github.com/SuzumeMCP/.github/blob/main/CONTRIBUTING.md) · [サポート](https://github.com/SuzumeMCP/.github/blob/main/SUPPORT.md) · [セキュリティ](https://github.com/SuzumeMCP/.github/blob/main/SECURITY.md)

## 📜 ライセンス

MIT — Copyright (c) 2026 SuzumeMCP Contributors
