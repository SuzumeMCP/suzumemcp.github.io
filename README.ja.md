<p align="center">
  <img src="https://raw.githubusercontent.com/SuzumeMCP/.github/main/assets/suzumemcp-banner.png" width="100%" alt="SuzumeMCP" />
</p>

<h1 align="center">SuzumeMCP</h1>
<p align="center"><b>🌐 suzumemcp.github.io — 公式サイト・ドキュメント・自動更新 JSON エンドポイント</b></p>

<p align="center">
  <a href="https://suzumemcp.dttjp.com">🌐 公式サイト</a> ・
  <a href="https://suzumemcp.dttjp.com/en/">🇺🇸 English</a> ・
  <a href="https://suzumemcp.dttjp.com/protocol/">📡 Protocol</a> ・
  <a href="https://github.com/SuzumeMCP">♡ GitHub Organization</a> ・
  <a href="https://github.com/SuzumeMCP/suzumemcp/releases">🎁 Releases</a> ・
  <a href="https://github.com/SuzumeMCP/plugins">🧸 Plugins</a>
</p>

<p align="center">
  <a href="README.md">English</a> ・ <b>日本語</b>
</p>

> 🌐 **SuzumeMCP の LP・ドキュメントサイト・自動更新 JSON エンドポイント** を配信する GitHub Pages リポジトリです。
>
> ✨ *MCP を、どの端末からでも。* — ただいま初回リリースの準備中だよ ♪

> 🚧 **SuzumeMCP はセルフホスト専用です。** 公式のクラウド版・ホスト版・SaaS 版は存在しません。下の「セルフホスト専用」の節と [NOTICE](NOTICE) の商標条項を見てね。

- 🏠 公開 URL（予定）: <https://suzumemcp.dttjp.com>
- 🚀 デプロイ: GitHub Actions（`actions/deploy-pages`）で **リポジトリ直下（`/`）** をそのまま配信
- 🌸 カスタムドメイン: `suzumemcp.dttjp.com`（`CNAME` ファイルに記載）

## 🗂️ 構成

| パス | 内容 |
| :--- | :--- |
| `index.html` | 日本語ランディングページ（Protocol / GitHub Org / Releases / Plugins へのリンク） |
| `en/index.html` | 英語ランディングページ |
| `protocol/index.html` | 日本語 Suzume Node Protocol 概要ページ（`/protocol/`） |
| `en/protocol/index.html` | 英語 Suzume Node Protocol 概要ページ（`/en/protocol/`） |
| `update/stable.json` | 安定版チャンネルの自動更新 JSON（現在は未リリースのプレースホルダー） |
| `update/prerelease.json` | 準安定版チャンネルの自動更新 JSON（現在は未リリースのプレースホルダー） |
| `assets/style.css` | 全ページ共通スタイルシート |
| `assets/suzume-bg.js` | 共通のゆめかわ雲背景 |
| `assets/icon.svg` | 共通アイコン（favicon 兼用） |
| `assets/banner.png` | ヒーロー・OGP 用バナー |
| `CNAME` | カスタムドメイン `suzumemcp.dttjp.com` |
| `.nojekyll` | Jekyll の処理を無効化（ファイルをそのまま配信） |
| `.github/workflows/pages.yml` | `main` への push で GitHub Pages にデプロイするワークフロー |
| `LICENSE` | Apache License 2.0（公式の英語原文そのまま） |
| `NOTICE` | 著作権表示と、Apache License 2.0 第6条に基づく商標・無断ホスティングサービスに関する注意 |
| `README.md` | 英語版 README（English） |
| `README.ja.md` | このファイル（日本語） |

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
- 📡 Suzume Node Protocol: <https://github.com/SuzumeMCP/suzume-node-protocol>
- 📚 アーキテクチャ確定仕様: <https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md>
- 🧸 プラグイン: <https://github.com/SuzumeMCP/plugins>
- 🎁 リリース: <https://github.com/SuzumeMCP/suzumemcp/releases>
- [コントリビューションガイド](https://github.com/SuzumeMCP/.github/blob/main/CONTRIBUTING.md) · [サポート](https://github.com/SuzumeMCP/.github/blob/main/SUPPORT.md) · [セキュリティ](https://github.com/SuzumeMCP/.github/blob/main/SECURITY.md)

## 🐤 セルフホスト専用

SuzumeMCP は **セルフホストのソフトウェア** です。SuzumeMCP に **公式のクラウド版・ホスト版・マネージド SaaS 版はありません**。SuzumeMCP Organization は、SuzumeMCP の名前を使う第三者のホスティングサービスを運営しておらず、推奨もしていません。

- ✅ 自前のサーバーでの運用、改修、自社製品への組み込み、自社の顧客や従業員への提供は、Apache License 2.0 の下で歓迎します（良識ある企業の利用も歓迎）。
- ⚠️ SuzumeMCP を使ったサービスを運用する場合でも、SuzumeMCP 公式のサービスであるかのように表示したり、公式の推奨・提携・関連があると示唆したりしないでください。
- 🚫 **Apache License 2.0 第6条** に基づき、事前の書面による許可なく、「SuzumeMCP」の名称・ワードマーク・ロゴを、ホスティングサービスの名称・ドメイン・ブランディングや、公式の推奨・提携の宣伝に使用することはできません。詳しくは [NOTICE](NOTICE) を見てね。

## 📜 ライセンス

**Apache License 2.0** — Copyright 2026 SuzumeMCP Contributors。詳しくは [LICENSE](LICENSE) と [NOTICE](NOTICE) を見てね。
