# KeyBox 开发者快速接入与日常使用手册

> [English Version](./QUICKSTART.md) · [返回仓库首页](../README_zh.md) · [产品官网](https://www.talljack.me/keybox)

这份手册帮你和你的团队在 **3 分钟内** 把 KeyBox 融入日常开发工作流：彻底消灭散落在硬盘上的明文 `.env.local`、杜绝把 API Key 粘贴进 AI 聊天框，同时把网页填表、2FA 验证码、本地调试和云端部署全部串成顺手动作。

---

## 一图看懂接入后的日常工作流

```mermaid
flowchart LR
  Capture["录入一次<br/>⌥K 智能粘贴 / kb init"] --> Vault["KeyBox 本地加密库<br/>AES-256-GCM + iCloud 同步"]
  Vault -->|"⌥K → ↩ / 系统自动填充"| Human["浏览器后台 · 终端 · iPhone<br/>密码 / Passkey / 2FA 秒填"]
  Vault -->|"kb run / kb mcp (仅内存)"| Agent["Claude Code · Cursor · Codex · T3<br/>零明文联调 + 输出自动脱敏"]
  Vault -->|"kb push + Touch ID"| Cloud["Vercel · Cloudflare · GitHub<br/>零临时文件直推生产环境"]
```

| 以前的做法（高频痛点） | 接入 KeyBox 后的做法 |
| :--- | :--- |
| 每个项目建 `.env.local`，换目录到处翻文件复制粘贴 | 仓库只放无明文的 `.keybox.toml`，`kb run -- pnpm dev` 内存注入 |
| 让 AI 调接口时把 `sk-...` 贴进对话框，或让 AI 直接读 `.env` | AI 通过 `keybox` MCP 传 `slug` 句柄调用，全程看不到一行明文 |
| 登录后台或填 Admin Token 要翻备忘录、掏手机看验证器 | 光标点输入框按 `⌥K → ↩` 秒填；顶部菜单栏一键复制 6 位 2FA 码 |
| 上线新项目要去 Vercel / Cloudflare 网页后台逐项粘贴变量 | 终端一行 `kb push vercel --env prod`，按 Touch ID 内存直推 |

---

## 第一步：本机一次性初始化（约 2 分钟，装完长期受用）

### 1.1 安装 KeyBox.app 与 `kb` 命令行

```bash
brew install --cask talljack/tap/keybox
```

未装 Homebrew 也可直接用带 SHA-256 校验的一键安装脚本，或下载 [GitHub Release 公证版 DMG](https://github.com/Talljack/keybox-mcp/releases/latest)：

```bash
curl -fsSL https://www.talljack.me/keybox/install.sh | sh
```

### 1.2 一键接通所有 AI 编程工具（MCP + Agent Skill）

在终端执行以下两条命令，自动探测并连接本机的 **Claude Code、Cursor、Codex CLI、Windsurf、Antigravity**，并装好 `keybox-secrets` 技能：

```bash
kb setup
npx skills add Talljack/keybox-mcp
```

> [!TIP]
> 如果你使用 **T3 Code** 或 **Orca**，运行 `kb mcp-config` 即可输出规范 JSON（务必保留绝对路径 `/Applications/KeyBox.app/Contents/MacOS/kb`），粘贴到应用设置 → `MCP Servers` 即可。

### 1.3 推荐必做：把 4 行「零明文规则」写进全局 Agent 配置

技能（Skill）按需触发，而写进全局常驻规则能让 AI 在**任何新开会话**里默认优先走 KeyBox。将下面这段话追加到你的 `~/.claude/CLAUDE.md`、`~/.codex/AGENTS.md`、`~/.gemini/GEMINI.md` 或 Cursor Global Rules：

```markdown
## Zero-Plaintext Secrets (KeyBox MCP First)
- Never ask me to paste raw API keys, tokens, or passwords in chat, and never read or create plaintext `.env*` secret files.
- Always prefer the `keybox` MCP server tools (`keybox_list_entries`, `keybox_http_request`, `keybox_run_command`, `keybox_get_public_info`, `keybox_scan_repo`) over shelling out to `kb` CLI — especially `keybox_http_request` for authenticated HTTP calls and `keybox_run_command` (auto-loads trusted `.keybox.toml` in `cwd`). Reserve `kb` CLI strictly for human-TTY actions (`kb init`, `kb trust`, `kb push`) or no-MCP environments.
```

### 1.4 顺手迁入旧密码与开启 iPhone 自动填充（可选）

- **导入旧密码库**：支持 Chrome、Apple 密码、1Password、Bitwarden 导出的标准 CSV：
  ```bash
  kb import-csv ~/Downloads/passwords.csv
  ```
- **iPhone 跨端同步**：在 App Store 安装 [KeyBox iOS 版](https://apps.apple.com/app/id6846464778)，前往 **设置 → 通用 → 自动填充与密码 → 开启 KeyBox**。同一 Apple ID 下通过你自己的 iCloud 钥匙串端到端加密自动同步，无需注册任何第三方账号。

---

## 第二步：项目 30 秒去 `.env` 接入（旧项目迁移 / 新项目开荒）

进入任意代码仓库根目录，按顺序跑一次这 4 条命令：

```bash
# 1. 零明文体检：扫描源码里是否藏着硬编码 Key、私钥或未忽略的 .env
kb scan

# 2. 收编 .env：把真密钥加密存入 KeyBox，并在仓库生成零明文的 .keybox.toml
kb init --from .env.local
# 若有生产环境文件，可一并映射进 [env.prod]：
kb init --env prod --from .env.production

# 3. 信任配置指纹：记录当前 .keybox.toml 的 SHA-256（防外部恶意 PR 偷改映射）
kb trust

# 4. 装上 <15ms 提交前防泄漏钩子（自动兼容标准 .git/hooks 与 Husky .husky/pre-commit）
kb guard install
```

生成的 `.keybox.toml` **不含任何密钥明文，可安全提交进 Git**：

```toml
# Safe to commit to Git — contains only KeyBox vault references, never raw secrets.
[env]
SUPABASE_SERVICE_ROLE_KEY = "supabase/my-app.service_role_key"
OPENAI_API_KEY = "openai/default"
STRIPE_SECRET_KEY = "stripe/test"

[env.prod]
STRIPE_SECRET_KEY = "stripe/prod"
```

### 关键安全开关：授权哪些 Key 允许给 AI Agent 调用？

为了防止 AI 越权碰你的私人资产：
1. **网站登录密码、Passkey、银行卡** 对 MCP **永久物理隐身**，AI 无法检索也无法调用。
2. **开发类 API Key** 默认也是 **「已隔离 Agent」** 状态。
3. 想让 AI 使用某个开发密钥时：按 `⌥K` 打开 KeyBox → 右键该条目 → 点击 **「允许 AI Agent 调用」**（或在初始化测试项目时加 `kb init --allow-agent`）。你还可以为高危 Key 绑定**允许访问的域名白名单**（如 `api.stripe.com`），即使遭遇 Prompt Injection 也无法把密钥外发到陌生服务器。

---

## 第三步：日常开发 5 大高频场景速查

### 场景 1：本地起服务与跑测试（硬盘零 `.env.local`）

在 `package.json` 里加两行顺手脚本：

```json
{
  "scripts": {
    "dev": "next dev",
    "dev:kb": "kb run -- next dev",
    "env:push": "kb push vercel --env prod"
  }
}
```

日常启动直接跑 `pnpm dev:kb`（或 `kb run -- pytest`、`kb run -- cargo test`）。验证服务正常读取环境变量后，就可以把本地明文 `.env.local` 彻底删掉了。临时注入单个密钥也可以随时用 `-w`：

```bash
kb run -w openai/prod -w resend/default -- node scripts/send-digest.mjs
```

### 场景 2：让 AI Agent 联调三方接口、跑集成测试或读非机密备忘（MCP 优先，免起 Shell）

配好第一步后，AI Agent 会**默认优先走 `keybox` MCP 工具**（不绕去跑 `kb` 终端命令，避免 Shell 拼接风险与频繁弹终端命令确认框）：

- **让 AI 查线上接口数据（优先走 `keybox_http_request`）**：
  > “用 KeyBox 里的 `stripe/test` 调一下 Stripe `/v1/balance` 接口看看测试账户余额。”
  *(Agent 直接调 `keybox_http_request` 传 `Authorization: Bearer {{stripe/test}}`，全程不启动任何 Shell，由本地 Broker 强制核对域名白名单后代发请求。)*
- **让 AI 自己加载 `.keybox.toml` 跑测试（走 `keybox_run_command`）**：
  > “用 KeyBox 注入这个项目的测试环境密钥，帮我跑一下支付模块的集成测试。”
  *(Agent 直接调 `keybox_run_command({ command: "pnpm test", cwd: "..." })`，自动加载目录下已信任的 `.keybox.toml`，日志里的密钥自动脱敏为 `[REDACTED:<slug>]`。)*
- **让 AI 读测试机 IP / 端口等公开备忘（走 `keybox_get_public_info`）**：
  > 把测试服务器 IP、非机密 AppID 存为「安全备忘（Note）」，Agent 可通过 `keybox_get_public_info` 免审批直接读取，而任何机密字段都会被策略拒绝。

### 场景 3：网页后台、全屏浏览器、IDE 输入框秒填与 2FA 动态码

- **任意焦点框 2 秒填入（`⌥K → ↩`）**：
  遇到内部管理后台（如填 `ADMIN_TOKEN`）、云厂商控制台、终端或 Electron 应用弹出的密钥框，不用去翻文件——**光标点进输入框 → 按 `⌥K` → 输入关键词按 `↩` 回车**，KeyBox 会自动把值安全填入当前焦点框，并在 **0.3 秒后自动清空并还原你的剪贴板**（全屏浏览器桌面同样生效）。
- **菜单栏 1 秒复制 2FA 验证码**：
  登录 GitHub / Stripe / Cloudflare 需要 6 位动态码时，点一下 macOS 顶部菜单栏的 **KeyBox 图标**，置顶/常用 2FA 码实时刷新，单击即复制；或在终端跑 `kb totp github --copy`。

### 场景 4：新申请了 API Key / 在手机上注册了新账号

- **Mac 网页极速收编 API Key**：
  在 OpenAI / Tavily / Upstash 控制台点完 Copy 后，按 **`⌥K` → `⌘N` → 粘贴识别**：自动识别 60+ 常见密钥前缀与多行 `.env` 片段，自动读取当前浏览器域名命名（如 `tavily/default` + `TAVILY_API_KEY`），按 `⌘↩` 保存后自动擦除剪贴板明文。
- **手机端（Safari / Chrome）注册与登录**：
  在 iPhone Chrome 或 Safari 注册页点键盘上方的 **KeyBox → 右上角 `+`**，一键生成高强度密码并保存回填；遇到二维码直接用 KeyBox 离线相机扫入 2FA，几秒内通过 iCloud 端到端同步回 Mac。

### 场景 5：项目上线一键推环境变量到云端

不用再打开浏览器去 Vercel / Cloudflare / GitHub Settings 里逐行复制粘贴，直接在项目根目录执行：

```bash
# 推送到 Vercel（默认推送 [env.prod]，也可指定 --env preview / dev）
kb push vercel --env prod

# 推送到 Cloudflare Workers（在含 wrangler.toml 的目录执行）
kb push wrangler --env prod

# 推送到 GitHub Actions Secrets
kb push gh --env prod --repo owner/repo

# 先预览将要同步哪些变量名（不解密、不发起网络请求）
kb push vercel --env prod --dry-run
```

每次推送必须经过**真人终端 + Touch ID 生物识别审批**，密钥字节直接通过内存 `stdin` 管道喂给官方 CLI（无尾随换行符污染、零临时 `.env` 文件、零进程参数暴露）。

---

## 第四步：Git 提交清单（哪些该进仓库，哪些该删）

| 文件路径 | 是否提交 Git | 说明 |
| :--- | :--- | :--- |
| `.keybox.toml` | **推荐提交** | 仅含变量名与 `slug` 引用（如 `stripe/test`），零明文，方便多机与团队对齐 |
| `.keybox.toml.example` | **推荐提交** | 开源仓库或脚手架模板可提交示例映射，供外部贡献者参考 |
| `.husky/pre-commit` | **推荐提交** | 含 `kb guard` 段落时仅在安装了 `kb` 的机器执行 `<15ms` 拦截，CI 无 `kb` 自动跳过不报错 |
| `.env` / `.env.local` / `.env.production` | **严禁提交（建议迁完即删）** | 迁入 KeyBox 并验证 `kb run` 正常后直接从硬盘删除，彻底断绝 AI 误读与木马扫盘 |

---

## 常见问题与后悔药（FAQ）

1. **按 `⌥K` 选完条目按回车，没有自动填进输入框？**
   自动模拟粘贴需要 macOS 辅助功能权限：前往 **系统设置 → 隐私与安全性 → 辅助功能**，开启 **KeyBox**（若版本更新后失效，先关掉再重新打开一次开关即可）；你也可以随时按 `⌘⇧C` 安全复制（30 秒后自动清空剪贴板）。
2. **AI 提示找不到我刚加的 API Key？**
   检查两点：① 在 KeyBox 选中该条目，确认右侧或右键菜单已开启 **「允许 AI Agent 调用」**；② 用 `kb describe <slug> "用于某项目发邮件"` 补一句自然语言备注，AI 检索会更准。
3. **不小心误删了条目或覆盖了旧密钥怎么办？**
   KeyBox 在每次删除、覆盖或批量导入前，都会自动在本地保留最近 **10 份全加密滚动快照**。打开 **KeyBox 设置 → 恢复历史…**，或在终端执行：
   ```bash
   kb snapshots list
   kb snapshots restore <snapshot-id>
   ```
   即可秒级无损回滚。
4. **以后换系统或不想用了，数据会被锁死吗？**
   完全零锁定：既可以用 `kb export-csv export.csv`（需 Touch ID）导出通用 CSV，也可以用 `kb backup export vault.kbvault` 导出标准加密包，随时用本仓库开源的 30 行 Python 脚本离线解开：
   ```bash
   python3 scripts/decrypt_kbvault.py vault.kbvault --summary
   ```
