<div align="center">
  <img src="./docs/screenshots/icon.png" width="76" height="76" alt="KeyBox Icon" />
  <h1>KeyBox</h1>
  <p><strong>Local-first macOS &amp; iOS vault for passwords, 2FA TOTP, bank cards, and zero-plaintext AI Agent secrets.</strong></p>

  <p>
    <a href="./README.md">English</a> · <a href="./README_zh.md">简体中文</a> · <a href="./docs/QUICKSTART.md"><strong>Daily Workflow Guide</strong></a> · <a href="https://www.talljack.me/keybox">Website</a> · <a href="https://github.com/Talljack/keybox-mcp/releases/latest">Download macOS DMG</a> · <a href="https://apps.apple.com/app/id6846464778">iOS App Store</a>
  </p>

  <p>
    <a href="https://github.com/Talljack/keybox-mcp/releases/latest"><img src="https://img.shields.io/badge/release-v0.6.0-2563EB?style=flat-square" alt="Release v0.6.0" /></a>
    <img src="https://img.shields.io/badge/macOS-14%2B%20Universal-111827?style=flat-square" alt="macOS 14+ Universal" />
    <a href="https://apps.apple.com/app/id6846464778"><img src="https://img.shields.io/badge/iOS-17%2B%20App%20Store-0EA5E9?style=flat-square" alt="iOS 17+" /></a>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-10B981?style=flat-square" alt="MIT License" /></a>
  </p>
</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/screenshots/vault-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="./docs/screenshots/vault-light.png" />
  <img alt="KeyBox macOS 3-Pane Vault in Dark and Light Themes" src="./docs/screenshots/vault-light.png" width="100%" />
</picture>

## Why KeyBox

Developers juggle two broken workflows: Apple Passwords and cloud password managers handle browser logins well, while API keys, multi-account tokens, and `.env.local` secrets end up pasted into AI chat windows or scattered across plaintext files on disk.

**KeyBox** unifies daily credentials (native AutoFill, Passkeys, RFC 6238 2FA codes, bank cards) with a local **Touch ID Broker + MCP Server (`kb`)** so Claude Code, Cursor, Codex, Windsurf, and T3 Code can run authenticated commands and HTTP calls **without ever reading a raw secret**.

## 30-Second Quick Start

### 1. Install KeyBox.app + `kb` CLI (macOS 14+, Apple Notarized)

Install via Homebrew Cask (installs `/Applications/KeyBox.app` and links `kb` into your `PATH`):

```bash
brew install --cask talljack/tap/keybox
```

Or install directly via the verified shell script / [GitHub Release DMG](https://github.com/Talljack/keybox-mcp/releases/download/v0.6.0/KeyBox-0.6.0-macOS.dmg):

```bash
curl -fsSL https://www.talljack.me/keybox/install.sh | sh
```

### 2. Connect AI Agents (MCP + Agent Skill)

Wire Claude Code, Cursor, Codex CLI, Windsurf, and Antigravity in one command, then install the universal `keybox-secrets` skill so agents prefer `kb` handles over `.env` files automatically:

```bash
kb setup
npx skills add Talljack/keybox-mcp
```

### 3. Migrate `.env`, Block Leaked Commits & Push to Cloud

Import `.env.local` and `.env.production` into KeyBox, generate a multi-environment `.keybox.toml` (`[env]` + `[env.prod]`), install a `<15ms` Git pre-commit secret guard, and push production secrets directly to Vercel / GitHub Actions / Cloudflare Workers via in-memory `stdin`:

```bash
kb scan
kb init
kb init --env prod --from .env.production
kb trust
kb guard install
kb run -- npm run dev
kb push vercel --env prod
```

## Interface Highlights

<table>
  <tr>
    <td width="33%" valign="top">
      <img src="./docs/screenshots/capture-light.png" alt="Smart Paste & .env Import" width="100%" />
      <br />
      <strong>Smart Paste &amp; 60+ API Key Formats</strong>
      <br />
      <sub>Auto-detects OpenAI, Anthropic, GitHub, Stripe, AWS, Supabase, multi-line <code>.env</code> blocks, and <code>otpauth://</code> URIs.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="./docs/screenshots/settings-mcp-light.png" alt="1-Click AI Agent MCP Setup" width="100%" />
      <br />
      <strong>1-Click AI Agent MCP Wiring</strong>
      <br />
      <sub>Detects installed coding agents and registers canonical absolute paths with automatic <code>.keybox.bak</code> backups.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="./docs/screenshots/spotlight-light.png" alt="Global Hotkey Quick Capture & Fill" width="100%" />
      <br />
      <strong>Universal <code>⌥K → ↩</code> Instant Fill</strong>
      <br />
      <sub>Works over fullscreen spaces and Electron apps (Cursor, T3 Code, VS Code, Terminal) with 0.3s clipboard auto-restore.</sub>
    </td>
  </tr>
</table>

## Zero-Plaintext AI Agent Architecture

```mermaid
flowchart LR
  Agent["AI Agent (Claude / Cursor / Codex)"] -->|"stdio MCP (slug only)"| KB["kb mcp"]
  KB -->|"Unix Socket + Peer PID check"| Broker["KeyBox.app Touch ID Broker"]
  Broker -->|"AES-256-GCM decrypt"| Vault["Local Encrypted Vault"]
  Broker -->|"Memory env + StreamRedactor"| Proc["Child Process / HTTPS API"]
```

> [!IMPORTANT]
> Personal items (`login`, `bank_card`, Passkeys) are invisible to MCP by default. Even for developer API keys, `allowAgentAccess` defaults to **deny** until you explicitly authorize the entry.

### Built-In MCP Tools (`kb mcp`)

| MCP Tool | Purpose | What Enters LLM Context |
| :--- | :--- | :--- |
| `keybox_list_entries` | Search developer keys & notes by provider, project, account, or query | Metadata, field names, env vars, masked preview (`sk-pro...9a2f`) |
| `keybox_get_public_info` | Read non-secret notes (e.g. hostnames/ports) or public fields (`client_id`) | Public text only (secret fields are blocked by policy) |
| `keybox_run_command` | Execute tests/scripts with secrets injected into child-process memory | Stream-redacted stdout/stderr (`[REDACTED:<slug>]`) |
| `keybox_http_request` | Send HTTPS requests expanding `{{slug}}` headers inside the local Broker | Redacted HTTP status, headers, and body (enforces domain allowlist) |
| `keybox_scan_repo` | Audit a repository for 60+ API key formats, PEM keys, DB URIs & `.env` files | File/line location, provider, env hint, and masked preview only |

### Agent IDE Compatibility Matrix

| Agent / IDE | Config File | Auto-Wired by `kb setup` |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude.json` | Yes (with `.keybox.bak` backup) |
| **Cursor** | `~/.cursor/mcp.json` | Yes (with `.keybox.bak` backup) |
| **Codex CLI** | `~/.codex/config.toml` | Yes (with `.keybox.bak` backup) |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` | Yes (with `.keybox.bak` backup) |
| **Antigravity** | `~/.gemini/antigravity/mcp_config.json` | Yes (with `.keybox.bak` backup) |
| **T3 Code / Orca** | App Settings → MCP Servers | Run `kb mcp-config` and paste JSON |

## How KeyBox Compares

| Capability | KeyBox | Plain `.env` Files | Cloud Password Managers | Apple Passwords |
| :--- | :--- | :--- | :--- | :--- |
| Zero backend servers & works 100% offline | Yes | Yes | No (vendor cloud) | Yes |
| Native macOS/iOS AutoFill, Passkeys & 2FA TOTP | Yes | No | Yes (paid) | Yes |
| Universal `⌥K → ↩` paste into Electron & Terminal | Yes | No | Partial | No |
| Zero-plaintext AI Agent MCP + live stream redaction | Yes | No (agents read raw `.env`) | Enterprise CLI only | No |
| Standalone Python backup decryptor & RFC 4180 CSV | Yes | N/A | Partial | CSV only |
| One-time Lifetime option (no mandatory subscription) | Free 15 / $9.99 Lifetime | Free | Annual subscription | Free |

## Verifiable Security & Zero Lock-In

- **Zero Developer Servers**: KeyBox makes zero analytics or telemetry requests. Optional Mac ↔ iPhone sync uses your own iCloud Drive + iCloud Keychain E2EE key (`AES-256-GCM`).
- **Cross-Process `flock` & Automatic Rolling Snapshots**: Concurrent GUI (`KeyBox.app`) and CLI (`kb`) writes are serialized via BSD `flock(2)` + SQLite WAL busy timeouts, and KeyBox automatically retains 10 encrypted local checkpoints before deletes or edits (`kb snapshots list` / `kb snapshots restore`).
- **Independent `.kbvault` Backup Decryptor**: Every `.kbvault` backup uses standard `PBKDF2-HMAC-SHA256` (600,000 iterations) + `AES-256-GCM`. Verify or decrypt any backup without KeyBox installed using [`scripts/decrypt_kbvault.py`](./scripts/decrypt_kbvault.py):

```bash
python3 -m pip install cryptography
python3 scripts/decrypt_kbvault.py my-backup.kbvault --summary
python3 scripts/decrypt_kbvault.py my-backup.kbvault --output recovered.json
```

- **Portable CSV Import & Export**: Migrate freely to and from Chrome, Apple Passwords, 1Password, and Bitwarden (`kb import-csv` / `kb export-csv`).

<details>
<summary><strong>Expand Full <code>kb</code> CLI Reference &amp; Manual MCP Snippet</strong></summary>

<br />

### Manual MCP JSON Config

Always use the canonical `/Applications/KeyBox.app/Contents/MacOS/kb` binary path (GUI apps spawn MCP servers without a shell, so `~` will not expand):

```json
{
  "mcpServers": {
    "keybox": {
      "command": "/Applications/KeyBox.app/Contents/MacOS/kb",
      "args": ["mcp"]
    }
  }
}
```

### Core `kb` CLI Commands

```bash
kb setup [--dry-run] [--json]               # Auto-connect installed AI coding agents
kb scan [path] [--staged] [--import]        # Zero-plaintext repo leak audit (60+ formats)
kb guard <install|uninstall|status>         # Install <15ms Git pre-commit secret guard
kb init [--from .env.local] [--env prod]    # Import .env into vault & write multi-env .keybox.toml
kb trust                                    # Trust current directory's .keybox.toml hash
kb run [--env prod] [-w slug]... -- <cmd>   # Run child command with in-memory secrets
kb push <vercel|gh|wrangler> [--env prod]   # Sync .keybox.toml secrets via stdin pipe + Touch ID
kb totp [query] [--copy]                    # Generate or copy 6-digit 2FA code (TTY + Touch ID)
kb ls [--provider <p>] [--project <p>]      # List vault metadata (zero plaintext)
kb search <query> [--json]                  # Search slugs, providers, tags, and notes
kb snapshots [list|create|restore <id>]     # Manage 10 rolling local encrypted checkpoints
kb import-csv <passwords.csv>               # Import Chrome / Apple / 1Password / Bitwarden CSV
kb export-csv <export.csv>                  # Export CSV (requires interactive TTY + Touch ID)
kb backup export <vault.kbvault>            # Export encrypted .kbvault backup
kb sync                                     # Run bidirectional iCloud E2EE sync
kb upgrade [--check]                        # SHA-256 + Apple Team ID verified self-upgrade
```

</details>

## What Lives in This Repository

- [`docs/QUICKSTART.md`](./docs/QUICKSTART.md) — 3-minute onboarding & 5-scenario daily developer workflow handbook
- [`skills/keybox-secrets/SKILL.md`](./skills/keybox-secrets/SKILL.md) — Universal Agent Skill (`npx skills add Talljack/keybox-mcp`)
- [`scripts/decrypt_kbvault.py`](./scripts/decrypt_kbvault.py) — Standalone `.kbvault` offline decryptor
- [GitHub Releases](https://github.com/Talljack/keybox-mcp/releases) — Signed & Apple-notarized `KeyBox-<version>-macOS.dmg` Universal binaries

## License & Support

- The Agent Skill, standalone `.kbvault` decryptor script, and documentation in this repository are licensed under the [MIT License](./LICENSE).
- The KeyBox macOS & iOS native binaries are distributed by [Talljack](https://www.talljack.me/keybox) (Free tier up to 15 items; optional Pro unlock).
- Questions, bug reports, or integration requests: open a [GitHub Issue](https://github.com/Talljack/keybox-mcp/issues) or visit [talljack.me/keybox/support](https://www.talljack.me/keybox/support).
