# xiaoye-MapleStory-dev

> 萧曳冒险岛（MapleStory）**全栈开发规范 Skill** —— 不绑定单一仓库，适用于任意 MapleStory 单机版 / 工具链（OdinMS、HeavenMS、Cosmic、BeiDou、自定义端等）。**仅供个人学习与单机版使用，严禁任何商业用途。**

本仓库是一个 **Agent Skill（技能包）**：把冒险岛全栈开发中反复踩的坑与团队约定固化为规范，让 AI 在服务端、前端、客户端插件、资源、构建、文档与提交各环节都按统一门禁执行。

---

## 目录

- [用途与免责声明](#用途与免责声明)
- [这是什么](#这是什么)
- [核心规范速览](#核心规范速览)
- [文件结构](#文件结构)
- [快速开始](#快速开始)
- [集成方法（Agent 平台）](#集成方法agent-平台)
- [配套工具链](#配套工具链)
- [使用方式](#使用方式)
- [更新与卸载](#更新与卸载)
- [FAQ](#faq)
- [文档索引](#文档索引)

---

## 用途与免责声明

> **仅供个人学习与技术研究，严禁任何商业用途。**

- **用途**：本规范面向**个人学习**与**单机版（本地 / 离线）**的冒险岛技术研究与开发实践。
- **严格禁止**：任何**商业用途**——包括但不限于对外运营、收费盈利、公开联网服务、商业分发或二次售卖。
- **风险自担**：使用者需自行承担使用风险与合规责任，请在合法合规的前提下使用，并尊重版权与相关方的权利。
- **第三方许可**：本仓库引用的第三方项目（BeiDou 系列等）各自遵循其许可证（如 AGPL-3.0），使用时须一并遵守。

---

## 这是什么

一套覆盖冒险岛全栈开发的闭环规范，涉及范围：

| 层面 | 内容 |
| --- | --- |
| 服务端 | Java / Netty，或 Spring 管理端；OdinMS 系遗留代码兼容 |
| 管理后台 / 前端 | Vue / React + 既有组件库，文案国际化 |
| 客户端插件 | `ijl15.dll` 劫持插件、IDA 逆向校准 |
| 资源 | WZ / IMG / XML、密钥转换、跨版本同步 |
| 客户端 UI 图 | Photoshop MCP 出图 + 原生 UI 规范（样板库 / 模板 / 状态派生 / 组件化·PSD / 布局契约与对齐校验，见 ui-photoshop.md、ui-layout-qa.md） |
| 数据库 | dbx MCP（须用户同意后接入）或用户自备数据库 MCP；默认只读，DDL/DML 须明确授权 |
| 工程 | 编码分层、单测与构建、产物保留、功能文档、原子提交 |

它不是工具，而是一份**行为准则**：AI 加载后会按「先抉择 → 再计划 → 后实现 → 验证 → 归档 → 提交」的流程工作。

---

## 核心规范速览

- **先抉择、再计划、后实现**：收到需求先全面思考并列出决策点请用户抉择，再用 Plan 模式一次性给出完整计划，确认后才实现。
- **规范优先 + 最小改动**：贴合当前项目既有约定，禁止借新功能改动无关代码。
- **验证门禁**：完成后必须跑通相关单测，并完成该层打包 / 构建。
- **禁止想象开发**：凡对应版本的功能，须先用客户端 IDA 或源码深入解析核心逻辑，并查全本地与网上完整资料再开发/移植；插件 / 二进制 / 协议改动必须用 IDA MCP 校准，禁止臆造偏移、签名与业务逻辑。
- **文档先行 + 台账**：需求文档完整闭环且深入；先出开发详细文档（含业务流程与修改点）并确认，再逐项实现，用执行台账防长流程失忆。
- **问题七问 + 按功能归档**：是不是问题/类型/处理/关联逻辑/改动边界/闭环/相似历史，逐项分析并按功能归档到 `xy_docs/`，防多 agent 臆想开发。
- **自定义扩展 vs 设计功能**：自定义扩展按原始文档开发；设计功能深度借鉴原生相似逻辑/布局/样式，UI 组件位置/间距/颜色/居中与相对背景色居中须与原端对齐。
- **WZ / IMG / XML 走 MCP**：优先 orange-wz 等工具，禁止手改二进制猜字段。
- **客户端 UI 图走 Photoshop MCP**：默认原生复刻；样板库 + prompt 模板；组件化拼装 + PSD 分层保留；先 `normal` 再派生多状态；**完整窗须 Layout Contract + 色区/安全区/对齐 PASS/FAIL**；版本目录递增（含 psd）；规范见 [ui-photoshop.md](ui-photoshop.md)、[ui-layout-qa.md](ui-layout-qa.md)；轻量布局 skill：`maplestory-ui-layout-qa`；接入见 [toolchain.md](toolchain.md#7-photoshop-mcp)。
- **数据库操作先问再接**：需直接碰库或全流程校验含库内数据时，先问集成 [dbx](https://github.com/t8y2/dbx) 或用户自备数据库 MCP；同意集成后再问 AI 协助下载 / 用户自下，装完后自动注入全局 `~/.cursor/mcp.json`；**无明确同意禁止 DDL/DML**（仅 SELECT / 只读）。见 [SKILL.md](SKILL.md)「数据库操作与 dbx MCP」、[toolchain.md §8](toolchain.md#8-dbx数据库可视化--mcp)。
- **资源同步意识**：多语言、多端、跨版本目录同步；道具资源保证完整性。
- **编码防乱码**：源码 / i18n 用 UTF-8，游戏封包与插件 narrow UI 多为 GBK。
- **闭环或显式预留**：逻辑 + 资源 + 配置 + i18n + 文档能齐则齐，否则写清预留与阻塞。
- **产物保留 + 最终实现文档**：可追溯、可回滚、可接续。
- **注释与分级日志**：关键节点打日志，调试期开 DEBUG，闭环后删除临时调试日志。
- **插件改完同步客户端**：占用冲突首遇询问，其后按用户选择执行。
- **同会话任务续作**：未完成任务主动防遗忘；用户叫停则标暂停不续作。
- **原子提交**：单一功能一次提交（仅在授权时）。

完整条款见 [SKILL.md](SKILL.md)。

---

## 文件结构

```text
xiaoye-MapleStory-dev/
├── SKILL.md                      # 主规范（含 frontmatter），AI 触发入口
├── checklist.md                  # 交付检查清单
├── feature-doc-template.md       # 功能最终实现逻辑文档模板
├── ida-replication-experience.md  # 通用 IDA 复刻经验（误判反模式 + IDA/WZ-IMG 互补决策树）
├── toolchain.md                  # 配套工具链集成指南（服务端/客户端/插件/MCP/MySQL 工具）
├── ui-photoshop.md               # 客户端 UI 绘制规范（含 §15 布局摘要）
├── ui-layout-qa.md               # 布局契约 / 色区安全区 / 对齐校验全文
├── maplestory-ui-layout-qa/      # 布局校验独立 skill（安装时一并注册）
│   └── SKILL.md
# 注：实际项目产出文档在 xy_docs/<功能名>/（随 git 提交）；临时测试在 _xy_test_temp/（真机后清理，不入库）
├── install.ps1                   # 一键安装脚本（Windows / PowerShell）
└── install.sh                    # 一键安装脚本（Linux / macOS / Git-Bash / WSL）
```

> ⚠️ Markdown **相互引用**；安装脚本会同时注册主 skill 与 `maplestory-ui-layout-qa`。
> 安装时请**整仓库复制**，只复制 `SKILL.md` 会导致链接断链。

---

## 快速开始

### 方式一：一键安装脚本（推荐）

**Windows / PowerShell**

```powershell
# 安装到 CodeBuddy 用户级（默认）
.\install.ps1 -Target codebuddy -Scope user

# 安装到 Cursor 用户级
.\install.ps1 -Target cursor

# 安装到当前项目级
.\install.ps1 -Target codebuddy -Scope project -ProjectPath .

# 覆盖已存在文件时不再询问
.\install.ps1 -Force

# 演练：只打印将要执行的动作，不写入
.\install.ps1 -WhatIf

# 工具链自检（只检测与提示，不自动安装）
.\install.ps1 -Check
```

**Linux / macOS / Git-Bash / WSL**

```bash
./install.sh --target codebuddy --scope user
./install.sh --target cursor
./install.sh --target codebuddy --scope project --project .
./install.sh --force
./install.sh --dry-run
./install.sh --check
```

### 方式二：手动复制

将仓库内 **5 个 Markdown** 复制到目标 skill 目录下的 `xiaoye-MapleStory-dev/`。

以 CodeBuddy 用户级为例：

```bash
mkdir -p ~/.codebuddy/skills/xiaoye-MapleStory-dev
cp SKILL.md checklist.md feature-doc-template.md toolchain.md ui-photoshop.md ida-replication-experience.md \
   ~/.codebuddy/skills/xiaoye-MapleStory-dev/
```

---

## 集成方法（Agent 平台）

### 目录对照

| 平台 | 用户级（全局，对本机所有项目生效） | 项目级（随仓库共享） |
| --- | --- | --- |
| **CodeBuddy** | `~/.codebuddy/skills/xiaoye-MapleStory-dev/` | `<工作区>/.codebuddy/skills/xiaoye-MapleStory-dev/` |
| **Cursor** | `~/.cursor/skills/xiaoye-MapleStory-dev/` | `<项目>/.cursor/skills/xiaoye-MapleStory-dev/` |
| **Claude Code** | `~/.claude/skills/xiaoye-MapleStory-dev/` | `<项目>/.claude/skills/xiaoye-MapleStory-dev/` |
| **通用（跨工具约定）** | `~/.agents/skills/xiaoye-MapleStory-dev/` | — |

> 每个 skill 是**一个独立目录**，目录内必须含 `SKILL.md`；目录名与 `SKILL.md` 的 `name` 保持一致（`xiaoye-MapleStory-dev`）。

### CodeBuddy

- **用户级 / 项目级**：按上表放置即可，无需注册命令。
- **IDE 图形化导入**：`设置（Settings）→ Skills 管理 → 「导入 Skill」`。
- **查看已加载**：输入 `/skills`，面板会列出所有 skill 及预估 token 数。
- **触发**：AI 按 `description` 自动判断调用；也可手动 `/xiaoye-MapleStory-dev`。
- **可见性控制**：在 `settings.json` 用 `skillOverrides` 调整（`on` / `name-only` / `user-invocable-only` / `off`）。

### Cursor

放到 `~/.cursor/skills/`（个人）或 `<项目>/.cursor/skills/`（项目）。
**不要**放进 `~/.cursor/skills-cursor/`（Cursor 内置保留目录）。

### Claude Code

放到 `~/.claude/skills/`（个人）或 `<项目>/.claude/skills/`（项目，可提交版本库共享）。
同名冲突优先级：**Enterprise > Personal > Project**。

### 通用 `.agents/skills`

`~/.agents/skills/` 是跨工具通用约定目录，多个 Agent（含 CodeBuddy）会识别其中的 skill。
若想让多个编辑器共用同一份 skill，优先装到这里。

---

## 配套工具链

本 skill 只提供**规范**；真正干活还需要一组源码与工具。完整获取 / 构建 / 启动 / MCP 接入说明见 **[toolchain.md](toolchain.md)**。

| 组件 | 用途 | 仓库 |
| --- | --- | --- |
| **服务端 BeiDou-Server** | GMS083 Java 服务端（登录 8484 / API 8686） | https://github.com/BeiDouMS/BeiDou-Server |
| **客户端** | v083 客户端（与服务端配套发布） | https://github.com/BeiDouMS/BeiDou-Server/releases |
| **插件 BeiDou-ijl15** | `ijl15.dll` 劫持插件（汉化 / 分辨率 / 上限突破） | https://github.com/BeiDouMS/BeiDou-ijl15 |
| **IDA MCP** | 让 AI 读 / 改 IDA Pro | https://github.com/mrexodia/ida-pro-mcp |
| **orange-wz** | WZ / IMG 资源编辑器 **+ MCP 服务** | https://github.com/gujichu/orange-wz |
| **Photoshop MCP** | 驱动本机 Adobe Photoshop 绘制 / 生成客户端 UI（Cursor：`npx @alisaitteke/photoshop-mcp`） | 接入见 [toolchain.md §7](toolchain.md#7-photoshop-mcp) |
| **dbx** | 数据库可视化 + MCP（须用户同意后接入；默认只读） | https://github.com/t8y2/dbx ；接入见 [toolchain.md §8](toolchain.md#8-dbx数据库可视化--mcp) |
| **NapMysqlTool** | 图形化 MySQL 启停 / 多实例管理 | https://github.com/SleepNap/NapMysqlTool |

**环境速记**：Java 21、MySQL 8、Node v20.15.0 + Yarn、Maven、Visual Studio 2019（SDK10 / v142）、IDA Pro 8.3+（推荐 9）、Python 3.11+ 与 uv。

> 不确定本机缺什么？运行 `.\install.ps1 -Check` 或 `./install.sh --check` 自检，并按 `toolchain.md` 补齐。

---

## 使用方式

- **自动触发**：在对话中提到冒险岛相关话题（开发功能、插件修改、WZ / IMG、道具、单机版、开发计划等），即会被加载。
- **手动触发**：`/xiaoye-MapleStory-dev`。

---

## 更新与卸载

- **更新**：重新拉取本仓库，重跑安装脚本（幂等覆盖即可）。
- **卸载**：删除目标目录下的 `xiaoye-MapleStory-dev/` 文件夹。

---

## FAQ

**Q：只复制 `SKILL.md` 可以吗？**
A：不行。主文件引用了其余文档（含 `toolchain.md` / `ui-photoshop.md`），必须整目录复制，否则链接失效。

**Q：CodeBuddy 与 Cursor 都装会冲突吗？**
A：不会，各平台目录相互独立。若希望统一维护，可只装到 `~/.agents/skills/`。

**Q：装了 skill 却提示缺工具 / 不会接 MCP？**
A：运行 `install.ps1 -Check`（或 `install.sh --check`）自检，再按 [toolchain.md](toolchain.md) 补齐服务端、插件、IDA MCP、orange-wz MCP、Photoshop MCP、dbx（可选）、MySQL 工具。Photoshop 见 [§7](toolchain.md#7-photoshop-mcp)；dbx 见 [§8](toolchain.md#8-dbx数据库可视化--mcp)（须先获用户同意再接入）。

**Q：skill 没被触发？**
A：确认目录名与 `SKILL.md` 的 `name` 一致；检查 `skillOverrides` 未被设为 `off`。

---

## 文档索引

| 文档 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | 开发规范主体：门禁、计划流程、闭环定义 |
| [toolchain.md](toolchain.md) | 配套工具链集成：服务端 / 客户端 / 插件 / IDA MCP / orange-wz MCP / Photoshop MCP / dbx MCP / MySQL 工具 |
| [ui-photoshop.md](ui-photoshop.md) | 客户端 UI 绘制：交互剧本、原生样板库、prompt 模板、状态派生、组件化/PSD、验收清单、入库 recipe；接入见 [toolchain.md §7](toolchain.md#7-photoshop-mcp) |
| [checklist.md](checklist.md) | 交付前逐项检查清单 |
| [feature-doc-template.md](feature-doc-template.md) | 功能最终实现逻辑文档模板 |
| [ida-replication-experience.md](ida-replication-experience.md) | 通用 IDA 复刻经验：8 类误判反模式 + IDA⇄WZ/IMG 互补（IDA 有的逻辑不人为补） |

---

## 许可证

本仓库规范文本可自由用于你的冒险岛**个人学习与单机版**项目（**严禁商业用途**，详见 [用途与免责声明](#用途与免责声明)）。
引用的第三方项目各自遵循其许可证：BeiDou 系列为 **AGPL-3.0**，ida-pro-mcp 为 **MIT**，NapMysqlTool 为 **MIT**。
