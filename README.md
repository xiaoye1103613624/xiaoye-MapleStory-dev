# xiaoye-maplestory-dev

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

接手已有工作时，先读 [开发经验](development-experience.md) 中对应的案例，再核对当前项目的代码和验收记录。

---

## 核心规范速览

- **接手工作**　先核用户决定、现行仓库、角色分工、实际实现和证据版本。旧待办按行为重新核对，保持暂停和待选事项的原状态。
- **制定计划**　对照目标、业务流程、修改点、风险和验收条件。只询问仍需用户决定的事项。小修可在原记录简写。
- **原生对照**　按版本核实逻辑和资源。WZ、IMG、资源 XML 读写先走 orange-wz。参考 [原生对照经验](ida-replication-experience.md)、[绘制规范](ui-photoshop.md) 和 [布局验收](ui-layout-qa.md)。
- **本机 083**　新开发使用 XiaoYe-MS-Client 和 XiaoYe-MS-Server。跨端先看服务端 `xy_docs/项目总控/README.md`。通过 PowerShell 7 的 `Invoke-Test.ps1` 在 D 盘隔离整轮测试。按本机工作流执行对应端编译和启动验收。插件构建或界面预览不会自动覆盖正式文件。
- **验证和交接**　先独立审查改动，再按原始目标逐项验收。同一轮绑定双端版本、产物和资源，分别说明模拟、实机和部署范围。按项目授权及分工做本地原子提交，单独核对推送和部署权限。

[跨会话开发经验](development-experience.md) 按 00 接手、01 客户端与移动端、02 持久化与后台、03 双端联调、04 界面资源、05 独立验收分节，附各专题的本机证据路径。

---

## 文件结构

```text
xiaoye-maplestory-dev/
├── SKILL.md                      # 主规范（含 frontmatter），AI 触发入口
├── development-experience.md      # 跨会话接手、双端开发案例与验收方法
├── checklist.md                  # 交付检查清单
├── feature-doc-template.md       # 功能最终实现逻辑文档模板
├── ida-replication-experience.md  # 通用 IDA 复刻经验（误判反模式 + IDA/WZ-IMG 互补决策树）
├── toolchain.md                  # 配套工具链集成指南（服务端/客户端/插件/MCP/MySQL 工具）
├── ui-photoshop.md               # 客户端 UI 绘制规范（含 §15 布局摘要）
├── ui-layout-qa.md               # 布局契约 / 色区安全区 / 对齐校验全文
├── maplestory-ui-layout-qa/      # 布局校验独立 skill（安装时一并注册）
│   └── SKILL.md
├── install.ps1                   # 一键安装脚本（Windows / PowerShell）
└── install.sh                    # 一键安装脚本（Linux / macOS / Git-Bash / WSL）
```

> ⚠️ Markdown **相互引用**；安装脚本会同时注册主 skill 与 `maplestory-ui-layout-qa`。
> 主技能注册名已从 `xiaoye-MapleStory-dev` 规范为 `xiaoye-maplestory-dev`。Windows 默认文件系统复用原目录。区分大小写的平台若仅有旧目录，脚本沿用旧位置以免安装两份。手动调用优先用小写名称。按目录索引的工具请核对其实际显示名。

---

## 快速开始

### 方式一：一键安装脚本（推荐）

**Windows / PowerShell**

```powershell
# 安装到通用用户技能目录（本机 083）
.\install.ps1 -Target agents -Scope user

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

参照 `install.ps1` 的 `$SkillFiles` 或 `install.sh` 的 `SKILL_FILES`，将列出的主技能文件放入 `xiaoye-maplestory-dev/`。另把 `maplestory-ui-layout-qa/SKILL.md` 与仓库根目录的 `ui-layout-qa.md` 一起放入同级的 `maplestory-ui-layout-qa/`。无需复制案例图片、历史工程或 Git 目录。

---

## 集成方法（Agent 平台）

### 目录对照

| 平台 | 用户级（全局，对本机所有项目生效） | 项目级（随仓库共享） |
| --- | --- | --- |
| **CodeBuddy** | `~/.codebuddy/skills/xiaoye-maplestory-dev/` | `<工作区>/.codebuddy/skills/xiaoye-maplestory-dev/` |
| **Cursor** | `~/.cursor/skills/xiaoye-maplestory-dev/` | `<项目>/.cursor/skills/xiaoye-maplestory-dev/` |
| **Claude Code** | `~/.claude/skills/xiaoye-maplestory-dev/` | `<项目>/.claude/skills/xiaoye-maplestory-dev/` |
| **通用（跨工具约定）** | `~/.agents/skills/xiaoye-maplestory-dev/` | — |

> 每个 skill 是**一个独立目录**，目录内必须含 `SKILL.md`；新安装时目录名与 `SKILL.md` 的 `name` 保持一致（`xiaoye-maplestory-dev`）。

### CodeBuddy

- **用户级 / 项目级**：按上表放置即可，无需注册命令。
- **IDE 图形化导入**：`设置（Settings）→ Skills 管理 → 「导入 Skill」`。
- **查看已加载**：输入 `/skills`，面板会列出所有 skill 及预估 token 数。
- **触发**：AI 按 `description` 自动判断调用；也可手动 `/xiaoye-maplestory-dev`。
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
- **手动触发**：`/xiaoye-maplestory-dev`。

---

## 更新与卸载

- **更新**：重新拉取本仓库，重跑安装脚本（幂等覆盖即可）。
- **卸载**　核对安装目录和自有改动后，按需移除主技能与布局技能各自的目录。

---

## FAQ

**Q：只复制 `SKILL.md` 可以吗？**
A：不行。主文件引用了开发经验、布局、工具链等配套文档，按安装清单一起复制。

**Q：CodeBuddy 与 Cursor 都装会冲突吗？**
A：不会，各平台目录相互独立。若希望统一维护，可只装到 `~/.agents/skills/`。

**Q：装了 skill 却提示缺工具 / 不会接 MCP？**
A：运行 `install.ps1 -Check`（或 `install.sh --check`）自检，再按 [toolchain.md](toolchain.md) 补齐服务端、插件、IDA MCP、orange-wz MCP、Photoshop MCP、dbx（可选）、MySQL 工具。Photoshop 见 [§7](toolchain.md#7-photoshop-mcp)；dbx 见 [§8](toolchain.md#8-dbx数据库可视化--mcp)（须先获用户同意再接入）。

**Q：skill 没被触发？**
A：确认目录名与 `SKILL.md` 的 `name` 一致；检查 `skillOverrides` 未被设为 `off`。

---

## 文档索引

开发和布局技能加载后，主会话在功能验收与交付时自动按工程、业务版本、资源系列和具体构建补录新经验。小版本只补差异，原始三份专题保留为历史基线。每次记录同时更新离线索引，无需重装技能。详见 [版本增量](xy_docs/开发复盘/版本增量.md) 和 [维护规范](xy_docs/开发复盘/维护规范.md)。此流程由会话执行，需能访问技能源码仓，不在后台监控项目或自动推送。

本机复盘可直接打开 [冒险岛客户端与 UI 离线索引](xy_docs/开发复盘/index.html)。支持中文功能名、类名、资源路径、版本、色值与双端处理类组合搜索。下载仓库后用浏览器打开，无需运行服务。源码与证据按快照标注，原始资源和本机报告未打包。

- [开发问题与版本经验](xy_docs/开发复盘/开发问题与版本经验.md) 按工程区分双仓 083、归档 282 和独立 XiaoYe-083，列出复现条件与验证范围。
- [客户端目录与功能](xy_docs/开发复盘/客户端UI目录.md) 从窗口、菜单和资源根追到双端处理，文末附索引更新方法。
- [配色、布局与资源分卷](xy_docs/开发复盘/版本配色与布局.md) 对照经典 083、国服 223 与台服 282.5 的具体窗口和控件。

| 文档 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | 主入口、计划、专项查证和两轮复核 |
| [development-experience.md](development-experience.md) | 00–05 会话经验和查证位置 |
| [ui-layout-qa.md](ui-layout-qa.md) | 布局契约、主题与回退、L1–L6 和实际命中 |
| [toolchain.md](toolchain.md) | 配套工具链集成：服务端 / 客户端 / 插件 / IDA MCP / orange-wz MCP / Photoshop MCP / dbx MCP / MySQL 工具 |
| [ui-photoshop.md](ui-photoshop.md) | 客户端 UI 绘制：交互剧本、原生样板库、prompt 模板、状态派生、组件化/PSD、验收清单、入库 recipe；接入见 [toolchain.md §7](toolchain.md#7-photoshop-mcp) |
| [checklist.md](checklist.md) | 交付前逐项检查清单 |
| [feature-doc-template.md](feature-doc-template.md) | 功能最终实现逻辑文档模板 |
| [ida-replication-experience.md](ida-replication-experience.md) | 通用 IDA 复刻经验：8 类误判反模式 + IDA⇄WZ/IMG 互补（IDA 有的逻辑不人为补） |

---

## 许可证

本仓库规范文本可自由用于你的冒险岛**个人学习与单机版**项目（**严禁商业用途**，详见 [用途与免责声明](#用途与免责声明)）。
引用的第三方项目各自遵循其许可证：BeiDou 系列为 **AGPL-3.0**，ida-pro-mcp 为 **MIT**，NapMysqlTool 为 **MIT**。
