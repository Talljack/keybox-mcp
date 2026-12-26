# KeyBox Developer Quickstart & Daily Workflow Guide

> [简体中文版](./QUICKSTART_zh.md) · [Back to Repository README](../README.md) · [Product Website](https://www.talljack.me/keybox)

This handbook gets you (or your team) from a fresh install to a **zero-plaintext daily development loop in 3 minutes**: no more `.env.local` files sitting on disk, no more pasting API keys into AI chat windows, and instant 1-keystroke credential/2FA filling across browsers, Electron editors, terminals, and iPhone.

---

## Your Daily Workflow at a Glance

```mermaid
flowchart LR
  Capture["Capture Once<br/>⌥K Smart Paste / kb init"] --> Vault["KeyBox Local Vault<br/>AES-256-GCM + iCloud E2EE"]
  Vault -->|"⌥K → ↩ / Native AutoFill"| Human["Browsers · IDE · Terminal · iPhone<br/>Instant Login, Passkey & 2FA Fill"]
  Vault -->|"kb run / kb mcp (in-memory)"| Agent["Claude Code · Cursor · Codex · T3<br/>Zero-Plaintext Runs & Stream Redaction"]
  Vault -->|"kb push + Touch ID"| Cloud["Vercel · Cloudflare · GitHub<br/>Zero-Temp-File Prod Secret Sync"]
```

| Old Habit (Fragile & Leaky) | With KeyBox |
| :--- | :--- |
| Hunting through scattered `.env.local` files across 15+ repos | Commit a zero-secret `.keybox.toml`; run `kb run -- pnpm dev` in memory |
| Pasting `sk-...` into AI chat or letting agents read raw `.env` files | Agents call `keybox` MCP using `slug` handles — zero raw secrets in context |
| Digging through notes for admin tokens or grabbing your phone for 2FA | Focus any input → press `⌥K → ↩`; click the macOS menu bar for live 6-digit 2FA |
| Manually copy-pasting production variables into Vercel / Cloudflare UIs | Run `kb push vercel --env prod`, approve with Touch ID, done via memory pipe |

---

## Step 1: One-Time Machine Setup (~2 Minutes)

### 1.1 Install `KeyBox.app` + `kb` CLI

```bash
brew install --cask talljack/tap/keybox
```

Without Homebrew, run the SHA-256 verified installer script or download the [Apple-notarized DMG](https://github.com/Talljack/keybox-mcp/releases/latest):

```bash
curl -fsSL https://www.talljack.me/keybox/install.sh | sh
```

### 1.2 Wire All Your AI Coding Tools (MCP + Agent Skill)

Run two commands to auto-detect and connect **Claude Code, Cursor, Codex CLI, Windsurf, and Antigravity**, plus install the universal `keybox-secrets` skill:

```bash
kb setup
npx skills add Talljack/keybox-mcp
```

> [!TIP]
> For **T3 Code** or **Orca**, run `kb mcp-config` to print the canonical JSON config (using `/Applications/KeyBox.app/Contents/MacOS/kb`) and paste it into App Settings → `MCP Servers`.

### 1.3 Recommended: Add 4 Lines to Your Global Agent Rules

Skills load on demand, whereas global rules ensure every new AI session defaults to KeyBox automatically. Append this block to `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`, or Cursor Global Rules:

```markdown
## Zero-Plaintext Secrets (KeyBox MCP First)
- Never ask me to paste raw API keys, tokens, or passwords in chat, and never read or create plaintext `.env*` secret files.
- Always prefer the `keybox` MCP server tools (`keybox_list_entries`, `keybox_http_request`, `keybox_run_command`, `keybox_get_public_info`, `keybox_scan_repo`) over shelling out to `kb` CLI — especially `keybox_http_request` for authenticated HTTP calls and `keybox_run_command` (auto-loads trusted `.keybox.toml` in `cwd`). Reserve `kb` CLI strictly for human-TTY actions (`kb init`, `kb trust`, `kb push`) or no-MCP environments.
```

### 1.4 Optional: Import Existing Passwords & Enable iPhone AutoFill

- **Migrate from Chrome / Apple Passwords / 1Password / Bitwarden**:
  ```bash
  kb import-csv ~/Downloads/passwords.csv
  ```
- **Sync with iPhone**: Install [KeyBox on the iOS App Store](https://apps.apple.com/app/id6846464778) and enable **Settings → General → AutoFill & Passwords → KeyBox**. Mac and iPhone sync end-to-end encrypted via your own iCloud Keychain with zero third-party accounts.

---

## Step 2: Onboard Any Repository in 30 Seconds

Inside any existing or brand-new project directory, run these 4 commands once:

```bash
# 1. Zero-plaintext audit for hardcoded keys, PEM files, DB URIs, or exposed .env files
kb scan

# 2. Import .env secrets into KeyBox and generate a zero-plaintext .keybox.toml
kb init --from .env.local
# Optional: map production overrides into [env.prod]
kb init --env prod --from .env.production

# 3. Pin and trust this repo's .keybox.toml SHA-256 fingerprint
kb trust

# 4. Install the <15ms Git pre-commit guard (supports .git/hooks and Husky .husky/pre-commit)
kb guard install
```

The generated `.keybox.toml` contains **zero raw secrets and is safe to commit to Git**:

```toml
# Safe to commit to Git — contains only KeyBox vault references, never raw secrets.
[env]
SUPABASE_SERVICE_ROLE_KEY = "supabase/my-app.service_role_key"
OPENAI_API_KEY = "openai/default"
STRIPE_SECRET_KEY = "stripe/test"

[env.prod]
STRIPE_SECRET_KEY = "stripe/prod"
```

### Security Gate: Allowing AI Agents to Use Specific Keys

KeyBox is **fail-closed** by design:
1. **Website logins, Passkeys, and bank cards** are **permanently invisible** to MCP — AI agents can never list or touch them.
2. **Developer API keys** also default to **Isolated from Agents** (`allowAgentAccess = false`).
3. To grant agent access to a specific dev key: press `⌥K` → right-click the item → click **Allow AI Agent Access** (or pass `kb init --allow-agent` for sandbox/test keys). You can also bind an **Allowed Domains** list (e.g. `api.stripe.com`) so prompt injection can never exfiltrate a key to an attacker domain.

---

## Step 3: 5 Everyday Workflows (Muscle-Memory Cheat Sheet)

### Workflow 1: Run Dev Servers & Tests Without `.env.local` on Disk

Add convenience scripts to `package.json`:

```json
{
  "scripts": {
    "dev": "next dev",
    "dev:kb": "kb run -- next dev",
    "env:push": "kb push vercel --env prod"
  }
}
```

Run `pnpm dev:kb` (or `kb run -- pytest`, `kb run -- cargo test`). Once verified, delete the plaintext `.env.local` from disk. For ad-hoc scripts without `.keybox.toml`, inject handles on the fly with `-w`:

```bash
kb run -w openai/prod -w resend/default -- node scripts/send-digest.mjs
```

### Workflow 2: Let AI Agents Debug APIs & Run Integration Suites (MCP-First, Zero Shell)

With Step 1 configured, AI agents **prefer `keybox` MCP tools automatically** instead of shelling out to `kb` CLI (eliminating shell-escaping leaks and repeated terminal approval prompts):

- **Inspect live third-party APIs (`keybox_http_request`)**:
  > *"Call Stripe `/v1/balance` via KeyBox using `stripe/test` and check our available test balance."*
  *(The agent calls `keybox_http_request` with `Authorization: Bearer {{stripe/test}}` — zero shell spawned, domain allowlist enforced inside the local Broker.)*
- **Run integration tests (`keybox_run_command` auto-loading `.keybox.toml`)**:
  > *"Use KeyBox to run the billing integration tests for this repo."*
  *(The agent calls `keybox_run_command({ command: "pnpm test", cwd: "..." })`, automatically loading the repo's trusted `.keybox.toml` and scrubbing stdout/stderr live as `[REDACTED:<slug>]`.)*
- **Share non-secret server notes (`keybox_get_public_info`)**:
  > Save staging IPs, ports, or public `client_id` values as a KeyBox **Note** — agents can read public notes directly via `keybox_get_public_info` while secret fields remain blocked.

### Workflow 3: Instant `⌥K → ↩` Paste Anywhere + Menu Bar 2FA

- **2-Second Universal Auto-Fill (`⌥K → ↩`)**:
  Click any input box in an admin dashboard, cloud console, Electron IDE, fullscreen browser, or terminal → press **`⌥K`** → type a few letters and hit **`↩` Return**. KeyBox injects the credential and **restores/clears your clipboard automatically after 0.3 seconds**.
- **1-Click Menu Bar 2FA Codes**:
  Click the **KeyBox icon** in the top macOS menu bar to view live 6-digit TOTP codes and countdowns for your pinned accounts — click once to copy, or run `kb totp github --copy`.

### Workflow 4: Capture New API Keys or Mobile Sign-Ups in Seconds

- **Smart Paste on Mac**:
  Copy a new key (or a multi-line `.env` snippet) from OpenAI, Upstash, Stripe, or Vercel → press **`⌥K` → `⌘N` → Smart Paste**. KeyBox recognizes 60+ key formats, grabs the active browser domain for naming, and wipes your clipboard on save (`⌘↩`).
- **Mobile Sign-Up on iPhone (Safari & Chrome)**:
  Tap **KeyBox → `+`** above the iOS keyboard to generate and autofill a strong password on any sign-up form, or scan a 2FA QR code offline — synced back to your Mac via iCloud E2EE.

### Workflow 5: Push Production Secrets to Cloud Platforms

Skip manual web dashboard copy-pasting and push directly from `.keybox.toml`:

```bash
# Vercel (defaults to [env.prod]; pass --env preview or --env dev as needed)
kb push vercel --env prod

# Cloudflare Workers (run inside directory with wrangler.toml)
kb push wrangler --env prod

# GitHub Actions repository secrets
kb push gh --env prod --repo owner/repo

# Dry-run preview (zero decryption, zero network calls)
kb push vercel --env prod --dry-run
```

Every `kb push` enforces **interactive human TTY + Touch ID** and streams raw UTF-8 secret bytes over in-memory `stdin` (no trailing newline corruption, zero temporary `.env` files, zero `ps` argument exposure).

---

## Step 4: What to Commit to Git (and What to Delete)

| File | Commit to Git? | Why |
| :--- | :--- | :--- |
| `.keybox.toml` | **Yes (Recommended)** | Holds only env var names and `slug` handles (`stripe/test`), zero plaintext secrets |
| `.keybox.toml.example` | **Yes (For templates/OSS)** | Shows contributors which handles to map without exposing personal vault slugs |
| `.husky/pre-commit` | **Yes** | The `kb guard` block runs `<15ms` when `kb` is present and gracefully skips on CI |
| `.env` / `.env.local` / `.env.production` | **Never (Delete after migration)** | Removing plaintext files from disk prevents accidental agent reads and malware sweeps |

---

## Troubleshooting & Safety Nets (FAQ)

1. **`⌥K → ↩` opens KeyBox but doesn't paste into the target input?**
   Grant Accessibility permission under **System Settings → Privacy & Security → Accessibility → KeyBox** (if macOS upgraded recently, toggle it off and back on once). You can also press `⌘⇧C` to copy with a 30-second concealed clipboard auto-clear.
2. **My AI Agent says an entry isn't found or access is denied?**
   Check two things: ① Right-click the entry in KeyBox and ensure **Allow AI Agent Access** is enabled; ② Add a short description (`kb describe <slug> "Used for transactional emails in my-app"`) so natural-language search matches immediately.
3. **Accidentally deleted or overwrote an important key?**
   KeyBox automatically saves **10 rolling encrypted snapshots** locally before every delete, edit, or import. Open **KeyBox Settings → Restore…** or run:
   ```bash
   kb snapshots list
   kb snapshots restore <snapshot-id>
   ```
4. **How do I export everything or recover backups without KeyBox installed?**
   Zero lock-in: run `kb export-csv export.csv` (Touch ID required) for standard CSV, or decrypt any `.kbvault` backup offline using the standalone 30-line Python script in this repo:
   ```bash
   python3 scripts/decrypt_kbvault.py vault.kbvault --summary
   ```
