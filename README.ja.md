<p align="center">
  <img src="https://raw.githubusercontent.com/SuzumeMCP/.github/main/assets/suzumemcp-banner.png" width="100%" alt="SuzumeMCP" />
</p>

# suzumemcp.github.io

<p align="center"><b>🌐 suzumemcp.github.io — 公式サイト・ドキュメント・自動更新 JSON エンドポイント</b></p>

<p align="center">
  <a href="https://suzumemcp.dttjp.com">🌐 公式サイト</a> ・
  <a href="https://suzumemcp.dttjp.com/en/">🇺🇸 English</a> ・
  <a href="https://suzumemcp.dttjp.com/protocol/">📡 Protocol</a> ・
  <a href="https://github.com/SuzumeMCP">♡ GitHub Organization</a> ・
  <a href="https://github.com/SuzumeMCP/suzumemcp/releases">🎁 Releases</a> ・
  <a href="https://github.com/SuzumeMCP/nodes">🧩 Nodes</a> ・
  <a href="https://github.com/SuzumeMCP/consoles">🖥️ Consoles</a>
</p>

<p align="center">
  <a href="README.md">English</a> ・ <b>日本語</b>
</p>

> 🌐 **SuzumeMCP のランディングページ・ドキュメントサイト・自動更新 JSON エンドポイント** を配信する GitHub Pages リポジトリです。
>
> ✨ *MCP を、どの端末からでも。*

> 🚧 **SuzumeMCP はセルフホスト専用です。** 公式のクラウド版・ホスト版・SaaS 版は存在しません。下の「セルフホスト専用」の節と [TRADEMARK.md](https://github.com/SuzumeMCP/.github/blob/main/TRADEMARK.md) の商標方針を見てね。

- 🏠 公開 URL: <https://suzumemcp.dttjp.com>
- 🚀 デプロイ: GitHub Actions（`actions/deploy-pages`）で **リポジトリ直下（`/`）** をそのまま配信
- 🌸 カスタムドメイン: `suzumemcp.dttjp.com`（`CNAME` ファイルに記載）

## 🗂️ 構成

| パス | 内容 |
| :--- | :--- |
| `index.html` | 日本語ランディングページ（Server / Nodes / Consoles / Protocol / Install / Errors へのリンク） |
| `en/index.html` | 英語ランディングページ |
| `server/index.html`・`en/server/index.html` | SuzumeMCP Server 概要（4 Profile・`server/docs/` 正本案内・146 件のエラー体系・互換性の要約） |
| `nodes/index.html`・`en/nodes/index.html` | Nodes ガイド（アウトバウンド SNP `v0.2.0`・`operations[]`・カタログ `registry.json`） |
| `consoles/index.html`・`en/consoles/index.html` | Consoles ガイド（`console-web` と `console-cli`（`suzumectl`）の使い分け・将来のネイティブアプリ方針） |
| `install/index.html`・`en/install/index.html` | Install ガイド（Releases・APT・RPM・自動更新 JSON・初回リリース前の状態・セルフホスト専用） |
| `errors/index.html`・`en/errors/index.html` | エラーコード検索ページ（146 件・名前空間フィルタ・`?code=` / `?q=` 直リンク） |
| `protocol/index.html` | 日本語 Suzume Node Protocol 概要ページ（`/protocol/`） |
| `en/protocol/index.html` | 英語 Suzume Node Protocol 概要ページ（`/en/protocol/`） |
| `update/stable.json` | 安定版チャンネルの自動更新 JSON |
| `update/prerelease.json` | 準安定版チャンネルの自動更新 JSON |
| `assets/icon.svg` | 既存の鳥 SVG（元アート。`favicon.svg` はこれに背景レイヤーを足したもの） |
| `assets/style.css` | 全ページ共通スタイルシート（ライト/ダークテーマ・ガラスパネル・スマホ対応） |
| `assets/suzume-bg.js` | 共通のゆめかわ雲背景・キラキラ演出（`.fx`）・ライト/ダーク切替 |
| `assets/errors.js` | `/errors/`・`/en/errors/` のクライアント側検索・フィルタ処理 |
| `assets/errors-data.json` | エラー検索ページが読む機械生成データ（146 件） |
| `favicon.ico` | 48×48 の favicon（ルート直下） |
| `favicon.svg` | ベクター favicon：既存の鳥 SVG（`assets/icon.svg`）にパステル背景レイヤーを敷いたもの（鳥の大きさ・配置・`viewBox` はそのまま） |
| `assets/banner-960.webp`・`assets/banner-1440.webp` | ヒーローバナーの WebP（全ページが `srcset` / `sizes` で読み込み） |
| `assets/banner.png` | SNS の `og:image` / `twitter:image` 互換用にのみ残置（HTML 画面では読み込まない） |
| `scripts/build_errors_json.py` | `server/docs/suzumemcp-errors-draft.md`（または JSON カタログ）から `assets/errors-data.json` を生成する標準ライブラリのみのスクリプト |
| `CNAME` | カスタムドメイン `suzumemcp.dttjp.com` |
| `.nojekyll` | Jekyll の処理を無効化（ファイルをそのまま配信） |
| `.github/workflows/pages.yml` | `main` への push でエラーカタログのベストエフォート同期を行ってから GitHub Pages にデプロイするワークフロー |
| `.github/workflows/sync-errors.yml` | `SuzumeMCP/server` から `assets/errors-data.json` を日次／手動同期（ダウングレードガード付き） |
| `LICENSE` | Apache License 2.0（公式の英語原文そのまま） |
| `NOTICE` | 著作権表示と商標方針への参照（商標方針は `.github` の `TRADEMARK.md`） |
| `README.md` | 英語版 README（English） |
| `README.ja.md` | このファイル（日本語） |

## 📦 自動更新 JSON

- `https://suzumemcp.dttjp.com/update/stable.json` — 安定版チャンネル
- `https://suzumemcp.dttjp.com/update/prerelease.json` — 準安定版チャンネル

スキーマはリリース・配布アーキテクチャ仕様（[`docs/architecture.md`](https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md) §6 および [`CONVENTIONS.md`](https://github.com/SuzumeMCP/.github/blob/main/docs/CONVENTIONS.md) §4）に準拠します。`assets.*.url` はすべて GitHub Releases のアセット直リンク（`releases/download/<tag>/...`）とし、`releases/latest/` は使いません。これらのファイルは、`SuzumeMCP/suzumemcp` で Stable / PreRelease が公開されたときにリリースワークフローが更新します。

## 🌍 カスタムドメインの DNS 設定（Cloudflare）

1. `suzumemcp.dttjp.com` の CNAME レコードを `suzumemcp.github.io` に向ける
2. Cloudflare プロキシ（オレンジ雲）を有効化
3. SSL/TLS モードを **Full (strict)** に設定
4. GitHub リポジトリの Settings → Pages で Custom domain が Verified になることを確認

> 📝 `suzumemcp.dttjp.com` 以外の配信ルール（`/apt/` は `SuzumeMCP/apt`、`/rpm/` は `SuzumeMCP/rpm` を Project Pages としてマウント、`/apt/pool/*` は Cloudflare 302 リダイレクト）は [`SuzumeMCP/suzumemcp/docs/architecture.md`](https://github.com/SuzumeMCP/suzumemcp/blob/main/docs/architecture.md) の §5 を参照してください。

## 🔗 関連リポジトリ

- 🏠 総括・仕様: [`SuzumeMCP/suzumemcp`](https://github.com/SuzumeMCP/suzumemcp)
- 🖥️ Server: [`SuzumeMCP/server`](https://github.com/SuzumeMCP/server)
- 📡 Suzume Node Protocol: [`SuzumeMCP/suzume-node-protocol`](https://github.com/SuzumeMCP/suzume-node-protocol)
- 🧩 Nodes: [`SuzumeMCP/nodes`](https://github.com/SuzumeMCP/nodes)
- 🎛️ コンソール: [`SuzumeMCP/consoles`](https://github.com/SuzumeMCP/consoles)
- 🎁 リリース: [`SuzumeMCP/suzumemcp/releases`](https://github.com/SuzumeMCP/suzumemcp/releases)
---

## 🐦 SuzumeMCP について

**SuzumeMCP** は、*MCP を、どの端末からでも。* を掲げるオープンソース・セルフホストの MCP（Model Context Protocol）エコシステムです。1 つの **Server**、外向き接続だけで動く **Suzume Node Protocol**（`v0.2.0`）、管理用の **コンソール**、あらゆる端末やサービスを安全に Server へつなぐ **Nodes** で構成されます。

### 🏠 リポジトリ

| リポジトリ | 役割 |
| :--- | :--- |
| [`SuzumeMCP/.github`](https://github.com/SuzumeMCP/.github) | Organization プロフィールと全リポジトリ共通のコミュニティファイル（Issue / PR テンプレート・セキュリティポリシー・コントリビューションガイド） |
| [`SuzumeMCP/server`](https://github.com/SuzumeMCP/server) | SuzumeMCP Server — Go 製エンジン、4 Profile（MCP / Console / API / Board）、`docs/` の正本仕様 |
| [`SuzumeMCP/suzume-node-protocol`](https://github.com/SuzumeMCP/suzume-node-protocol) | Suzume Node Protocol 公式仕様書・機械可読スキーマバンドル（`v0.2.0`） |
| [`SuzumeMCP/nodes`](https://github.com/SuzumeMCP/nodes) | 公式＆コミュニティ Nodes のカタログレジストリ（`registry.json`） |
| [`SuzumeMCP/consoles`](https://github.com/SuzumeMCP/consoles) | 管理コンソールのカタログ — `console-web` と `console-cli` をまとめて紹介 |
| [`SuzumeMCP/console-web`](https://github.com/SuzumeMCP/console-web) | 管理者 WebUI / PWA（Console Profile） |
| [`SuzumeMCP/console-cli`](https://github.com/SuzumeMCP/console-cli) | `suzumectl` — GUI 依存ゼロの管理者 CLI、クロスコンパイルで全 OS 対応 |
| [`SuzumeMCP/suzumemcp`](https://github.com/SuzumeMCP/suzumemcp) | 総合案内・リリース／配布アーキテクチャ・統合 Stable / PreRelease リリースの umbrella リポジトリ |
| [`SuzumeMCP/suzumemcp.github.io`](https://github.com/SuzumeMCP/suzumemcp.github.io) | ランディングページ・ドキュメントサイト・自動更新 JSON（`/update/stable.json`, `/update/prerelease.json`） |
| [`SuzumeMCP/apt`](https://github.com/SuzumeMCP/apt) | Debian / Ubuntu 向け APT リポジトリのメタデータ＆公開鍵（`/apt/`） |
| [`SuzumeMCP/rpm`](https://github.com/SuzumeMCP/rpm) | Fedora / RHEL 向け DNF/RPM リポジトリのメタデータ＆公開鍵（`/rpm/`） |

### 🌐 配信・ドキュメント

- 公式サイト: <https://suzumemcp.dttjp.com> ・ Organization: <https://github.com/SuzumeMCP>
- Releases: <https://github.com/SuzumeMCP/suzumemcp/releases>
- 自動更新 JSON: `https://suzumemcp.dttjp.com/update/stable.json` / `https://suzumemcp.dttjp.com/update/prerelease.json`
- パッケージリポジトリ: `https://suzumemcp.dttjp.com/apt/`（APT）・`https://suzumemcp.dttjp.com/rpm/`（DNF/RPM）
- 共通規約: [`REPOSITORY_LAYOUT.md`](https://github.com/SuzumeMCP/.github/blob/main/docs/REPOSITORY_LAYOUT.md) ・ [`CONVENTIONS.md`](https://github.com/SuzumeMCP/.github/blob/main/docs/CONVENTIONS.md)

### 🤝 コントリビューション

- [コントリビューションガイド](https://github.com/SuzumeMCP/.github/blob/main/CONTRIBUTING.md)（Apache License 2.0 ＋ DCO 署名）
- [サポート](https://github.com/SuzumeMCP/.github/blob/main/SUPPORT.md) ・ [セキュリティポリシー](https://github.com/SuzumeMCP/.github/blob/main/SECURITY.md) ・ [行動規範](https://github.com/SuzumeMCP/.github/blob/main/CODE_OF_CONDUCT.md)

## 🐤 セルフホスト専用

SuzumeMCP は **セルフホストのソフトウェア** です。SuzumeMCP に **公式のクラウド版・ホスト版・マネージド SaaS 版はありません**。SuzumeMCP Organization は、SuzumeMCP の名前を使う第三者のホスティングサービスを運営しておらず、推奨もしていません。

- ✅ 自前のサーバーでの運用、改修、自社製品への組み込み、自社の顧客や従業員への提供は、Apache License 2.0 の下で歓迎します（良識ある企業の利用も歓迎）。
- ⚠️ SuzumeMCP を使ったサービスを運用する場合でも、SuzumeMCP 公式のサービスであるかのように表示したり、公式の推奨・提携・関連があると示唆したりしないでください。
- 🚫 **Apache License 2.0 第6条** に基づき、事前の書面による許可なく、「SuzumeMCP」の名称・ワードマーク・ロゴを、ホスティングサービスの名称・ドメイン・ブランディングや、公式の推奨・提携の宣伝に使用することはできません。詳しくは [TRADEMARK.md](https://github.com/SuzumeMCP/.github/blob/main/TRADEMARK.md) と [NOTICE](NOTICE) を見てね。

## 📜 ライセンス

**Apache License 2.0** — Copyright 2026 SuzumeMCP Contributors。詳しくは [LICENSE](LICENSE) と [NOTICE](NOTICE) を見てね。
