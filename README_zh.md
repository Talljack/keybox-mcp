<div align="center">
  <img src="./docs/screenshots/icon.png" width="76" height="76" alt="KeyBox Icon" />
  <h1>KeyBox 密钥盒</h1>
  <p><strong>本地优先的 macOS &amp; iOS 密码、2FA 动态码、银行卡与 AI Agent 零明文密钥保险库。</strong></p>

  <p>
    <a href="./README.md">English</a> · <a href="./README_zh.md">简体中文</a> · <a href="./docs/QUICKSTART_zh.md"><strong>快速接入与日常使用手册</strong></a> · <a href="https://www.talljack.me/keybox">产品官网</a> · <a href="https://github.com/Talljack/keybox-mcp/releases/latest">下载 macOS 公证版 DMG</a> · <a href="https://apps.apple.com/app/id6846464778">iOS App Store</a>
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
  <img alt="KeyBox macOS 深浅双色三栏主界面" src="./docs/screenshots/vault-light.png" width="100%" />
</picture>

## 为什么做 KeyBox

开发者日常管密钥长期割裂成两套脆弱方案：系统自带「密码」能填网页登录，却装不下多账号 API Key 与多行 `.env.local`；而做 AI 辅助开发时，密钥不是散落在本地明文 `.env` 被 Agent 直接读取，就是被迫粘贴进聊天框留在上下文日志里。

**KeyBox** 把个人高频凭据（系统级自动填充、Passkeys、内置标准 2FA 验证器、银行卡）与本地 **Touch ID 代理 + MCP 服务（`kb`）** 合二为一，让 Claude Code、Cursor、Codex、Windsurf 与 T3 Code 在**全程看不到一行密钥明文**的前提下完成测试、部署与接口调用。

## 30 秒快速上手

### 1. 安装 KeyBox.app + `kb` 命令行（macOS 14+，Apple 官方公证）

推荐通过 Homebrew Cask 一行安装（自动放入 `/Applications/KeyBox.app` 并配置 `kb` 命令）：

```bash
brew install --cask talljack/tap/keybox
```

或使用校验 SHA-256 的安装脚本 / 直接下载 [GitHub Release DMG](https://github.com/Talljack/keybox-mcp/releases/download/v0.6.0/KeyBox-0.6.0-macOS.dmg)：

```bash
curl -fsSL https://www.talljack.me/keybox/install.sh | sh
```

### 2. 一键接入全部 AI Agent（MCP + Agent Skill）

自动探测本机已安装的编码工具并写入 MCP 配置，同时安装 `keybox-secrets` 技能，让 Agent 主动用 `kb` 句柄替代索要明文或偷读 `.env`：

```bash
kb setup
npx skills add Talljack/keybox-mcp
```

### 3. 扫描泄漏、多环境 `.env` 迁移、Git 提交拦截与一键推云端

在任意代码仓库内执行：1 秒扫描源码硬编码密钥与 `.env` 暴露、生成支持 `[env]` + `[env.prod]` 的多环境 `.keybox.toml`、安装 `<15ms` 的 Git `pre-commit` 防泄漏钩子，并通过内存管道一键同步到 Vercel / GitHub Actions / Cloudflare Workers：

```bash
kb scan
kb init
kb init --env prod --from .env.production
kb trust
kb guard install
kb run -- npm run dev
kb push vercel --env prod
```

## 核心界面一览

<table>
  <tr>
    <td width="33%" valign="top">
      <img src="./docs/screenshots/capture-light.png" alt="智能粘贴与 .env 批量拆条" width="100%" />
      <br />
      <strong>智能粘贴与 60+ 密钥前缀识别</strong>
      <br />
      <sub>自动识别 OpenAI、Anthropic、GitHub、Stripe、AWS、Supabase、多行 <code>.env</code> 与 <code>otpauth://</code> 动态码。</sub>
    </td>
    <td width="33%" valign="top">
      <img src="./docs/screenshots/settings-mcp-light.png" alt="AI Agent 一键连接面板" width="100%" />
      <br />
      <strong>AI Agent / IDE 一键接入面板</strong>
      <br />
      <sub>自动探测已安装的 Agent 工具并写入规范绝对路径，修改前自动生成 <code>.keybox.bak</code> 备份。</sub>
    </td>
    <td width="33%" valign="top">
      <img src="./docs/screenshots/spotlight-light.png" alt="全局快捷键速录与填入" width="100%" />
      <br />
      <strong>全屏与任意窗口 <code>⌥K → ↩</code> 秒填</strong>
      <br />
      <sub>覆盖全屏桌面及 Cursor、T3 Code、VS Code、终端等输入框，注入后 0.3 秒自动还原剪贴板。</sub>
    </td>
  </tr>
</table>

## 零明文 AI Agent 安全架构

```mermaid
flowchart LR
  Agent["AI Agent (Claude / Cursor / Codex)"] -->|"stdio MCP (仅传 slug)"| KB["kb mcp"]
  KB -->|"Unix Socket + 进程签名校验"| Broker["KeyBox.app Touch ID 代理"]
  Broker -->|"AES-256-GCM 本地解密"| Vault["本地加密保险库"]
  Broker -->|"子进程内存注入 + 输出流脱敏"| Proc["业务命令 / HTTPS 接口"]
```

> [!IMPORTANT]
> 个人凭据（网站密码、Passkey、银行卡）对 MCP 彻底隐身；即便是开发类 API Key，`allowAgentAccess` 默认也是**关闭隔离**状态，需你显式勾选放行后才允许被代理调用。

### 内置 MCP 工具清单（`kb mcp`）

| MCP 工具名 | 用途说明 | 进入大模型上下文的内容 |
| :--- | :--- | :--- |
| `keybox_list_entries` | 按服务商、项目、账号或自然语言备注检索开发密钥 | 元数据、字段名、默认环境变量名、掩码预览（`sk-pro...9a2f`） |
| `keybox_get_public_info` | 读取非机密开发备忘（如测试机 IP/端口）或公开字段（`client_id`） | 仅公开文本（请求机密字段会被策略直接拒绝） |
| `keybox_run_command` | 将密钥仅注入子进程内存执行测试或部署脚本 | 经实时流式脱敏的 stdout/stderr（`[REDACTED:<slug>]`） |
| `keybox_http_request` | 在本地 Broker 内展开 `{{slug}}` 请求头代发 HTTPS 请求 | 脱敏后的响应状态与正文（强制校验目标域名白名单） |
| `keybox_scan_repo` | 扫描代码仓库中的 60+ 密钥前缀、PEM 私钥、数据库 URI 与 `.env` | 仅返回文件行号、服务商、环境变量建议名与掩码预览 |

### Agent / IDE 平台兼容矩阵

| Agent / IDE | 配置文件路径 | `kb setup` 自动接入 |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude.json` | 支持（自动备份 `.keybox.bak`） |
| **Cursor** | `~/.cursor/mcp.json` | 支持（自动备份 `.keybox.bak`） |
| **Codex CLI** | `~/.codex/config.toml` | 支持（自动备份 `.keybox.bak`） |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` | 支持（自动备份 `.keybox.bak`） |
| **Antigravity** | `~/.gemini/antigravity/mcp_config.json` | 支持（自动备份 `.keybox.bak`） |
| **T3 Code / Orca** | 应用设置 → MCP Servers | 运行 `kb mcp-config` 复制粘贴 JSON |

## 与其他方案对比

| 核心能力 | KeyBox | 明文 `.env` 文件 | 传统云端密码库 | 系统自带「密码」 |
| :--- | :--- | :--- | :--- | :--- |
| 零自建服务器 · 100% 离线可用 | 支持 | 支持 | 不支持（托管云端） | 支持 |
| 系统级 AutoFill、Passkeys 与内置 2FA | 支持 | 不支持 | 支持（付费） | 支持 |
| `⌥K → ↩` 任意 Electron / 终端焦点框秒填 | 支持 | 不支持 | 部分支持 | 不支持 |
| AI Agent 零明文 MCP + 输出流实时脱敏 | 支持 | 不支持（AI 直接读明文） | 仅企业版 CLI | 不支持 |
| 独立 Python 备份解密脚本与通用 CSV 迁移 | 支持 | 不适用 | 部分支持 | 仅 CSV |
| 买断制可选（无强制年年续费） | 免费 15 条 / ¥68 终身买断 | 免费 | 按年订阅 | 免费 |

## 可亲自验证的安全边界与零数据锁定

- **断网与抓包零外连**：KeyBox 无任何统计分析 SDK 或自建后端。可选的 Mac ↔ iPhone 同步直接走你本人的 iCloud Drive + iCloud 钥匙串端到端加密密钥（`AES-256-GCM`）。
- **跨进程 `flock` 防并发丢数 + 本地自动滚动快照**：通过 BSD `flock(2)` 文件排他锁与 SQLite WAL 超时机制保证 GUI 与多路 CLI 并发写入零丢失；每次删除或覆盖前自动在本地保留最近 10 份加密快照（`kb snapshots list` / `kb snapshots restore` 秒级回滚）。
- **开源独立 `.kbvault` 解密脚本**：`.kbvault` 备份采用标准 `PBKDF2-HMAC-SHA256`（600,000 轮）+ `AES-256-GCM`。即使电脑未安装 KeyBox，也可随时用本仓库的 [`scripts/decrypt_kbvault.py`](./scripts/decrypt_kbvault.py) 离线验证或解开备份：

```bash
python3 -m pip install cryptography
python3 scripts/decrypt_kbvault.py my-backup.kbvault --summary
python3 scripts/decrypt_kbvault.py my-backup.kbvault --output recovered.json
```

- **标准 CSV 自由迁入迁出**：兼容 Chrome、Apple 密码、1Password 与 Bitwarden 标准 CSV 导入导出（`kb import-csv` / `kb export-csv`）。

<details>
<summary><strong>展开查看完整 <code>kb</code> CLI 命令速查与手动 MCP 配置</strong></summary>

<br />

### 手动配置 MCP JSON

GUI 客户端启动 MCP 时不经过 Shell 展开 `~`，请始终使用规范绝对路径 `/Applications/KeyBox.app/Contents/MacOS/kb`：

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

### 常用 `kb` 命令速查

```bash
kb setup [--dry-run] [--json]               # 自动探测并连接本机 AI Agent
kb scan [path] [--staged] [--import]        # 零明文扫描仓库硬编码密钥与 .env 暴露
kb guard <install|uninstall|status>         # 安装 <15ms Git pre-commit 提交防泄漏钩子
kb init [--from .env.local] [--env prod]    # 将 .env 迁入保险库并生成多环境 .keybox.toml
kb trust                                    # 校验并信任当前仓库的 .keybox.toml 哈希
kb run [--env prod] [-w slug]... -- <cmd>   # 将密钥注入子进程内存执行命令
kb push <vercel|gh|wrangler> [--env prod]   # 经 Touch ID 审批通过内存管道同步云端环境变量
kb totp [query] [--copy]                    # 终端生成或复制 6 位 2FA 动态码
kb ls [--provider <p>] [--project <p>]      # 列出条目元数据（零明文）
kb search <query> [--json]                  # 按名称、服务商、标签或自然语言备注检索
kb snapshots [list|create|restore <id>]     # 查看或恢复最近 10 份本地自动加密快照
kb import-csv <passwords.csv>               # 导入 Chrome / Apple / 1Password / Bitwarden CSV
kb export-csv <export.csv>                  # 生物识别校验后导出通用 CSV
kb backup export <vault.kbvault>            # 导出口令加密的 .kbvault 备份
kb sync                                     # 执行 iCloud 端到端加密双向同步
kb upgrade [--check]                        # 强校验 SHA-256 与 Apple Team ID 一键升级
```

</details>

## 本仓库包含内容

- [`docs/QUICKSTART_zh.md`](./docs/QUICKSTART_zh.md) — 3 分钟快速接入与日常 5 大开发场景使用手册（含全局 Agent 规则模板）
- [`skills/keybox-secrets/SKILL.md`](./skills/keybox-secrets/SKILL.md) — 通用 AI Agent 技能定义（支持 `npx skills add Talljack/keybox-mcp`）
- [`scripts/decrypt_kbvault.py`](./scripts/decrypt_kbvault.py) — 独立零锁定的 `.kbvault` 离线解密脚本
- [GitHub Releases](https://github.com/Talljack/keybox-mcp/releases) — Apple Developer ID 签名并公证的 `KeyBox-<version>-macOS.dmg` 安装包

## 开源协议与技术支持

- 本仓库内的 Agent Skill、`.kbvault` 独立解密脚本与文档采用 [MIT License](./LICENSE) 开源。
- KeyBox macOS 与 iOS 客户端安装包由 [Talljack](https://www.talljack.me/keybox) 构建分发（免费版永久支持 15 条全功能加密条目，可按需解锁 Pro）。
- 问题反馈、Bug 提交或工具适配建议：欢迎提交 [GitHub Issue](https://github.com/Talljack/keybox-mcp/issues) 或访问 [talljack.me/keybox/support](https://www.talljack.me/keybox/support)。
