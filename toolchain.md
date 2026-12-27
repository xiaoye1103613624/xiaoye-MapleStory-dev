# 配套工具链与集成指南（BeiDou / MapleStory v083）

> 本文件是 `xiaoye-maplestory-dev` skill 的 **reference 文档**（按需加载，不必常驻上下文）。
> 目标：把「冒险岛全栈开发」所需的源码、客户端、插件、MCP 工具与 MySQL 工具一次说明白，
> 避免「装了 skill 却没有工具」或「不知道 MCP 怎么接」。
>
> 文内路径统一用 `~`（用户主目录）与 `<...>` 占位；Windows 命令以 `E:\project` 为示例根目录，请按自己机器替换。

---

## 本机 XiaoYe 083 入口

在新双仓工作时，先按 [主技能](SKILL.md) 的本机工作流及对应仓库规范核实项目、工具和实例。§2–4 与 §11–12 以旧 BeiDou 组件为例，其中的启动顺序、端口和 x86 插件配置仅供该环境参考。新客户端按项目脚本全量构建 x64。旧服进程或端口可用不能证明新服已运行。

本机 083 的构建、启动测试、截图和资源中转用 PowerShell 7 的 `Invoke-Test.ps1` 包住整轮，显式临时路径在本轮 D 盘目录。工具升级或连接异常时，先用 `python "$HOME\.codex\maple083\doctor.py"` 核本机配置，再实际验证所需连接。只按任务与授权范围改动配置。

## 快速导航

| 我想做的事 | 去看 |
| --- | --- |
| 备齐运行环境 | [0. 环境依赖总表](#0-环境依赖总表) |
| 跑起服务端 | [2. 服务端 BeiDou-Server](#2-服务端-beidou-server) |
| 安装客户端 | [3. 客户端](#3-客户端) |
| 编译并部署插件 | [4. 插件 BeiDou-ijl15](#4-插件-beidou-ijl15) |
| 让 AI 能读 IDA | [5. IDA MCP（ida-pro-mcp）](#5-ida-mcpida-pro-mcp) |
| 让 AI 用 REA 做逆向调查 | [5.7 REA（rea-agents）](#57-rearea-agents) |
| 截图元素定位（仅兜底） | [5.8 截图兜底（OmniParser）](#58-截图兜底omniparser) |
| 让 AI 能改 WZ/IMG | [6. orange-wz（资源修改器 + MCP）](#6-orange-wz资源修改器--mcp) |
| 让 AI 能画客户端 UI | [7. Photoshop MCP](#7-photoshop-mcp) |
| 让 AI 查 / 看数据库 | [8. dbx（数据库可视化 + MCP）](#8-dbx数据库可视化--mcp) |
| 启停 MySQL | [9. NapMysqlTool](#9-napmysqltool) |
| 接入 MCP 客户端 | [10. MCP 客户端配置模板](#10-mcp-客户端配置模板) |
| 按顺序启动整套环境 | [11. 推荐启动顺序](#11-推荐启动顺序) |
| 一次性就绪检查 | [12. 工具链就绪检查清单](#12-工具链就绪检查清单) |
| 排障 | [13. 常见故障排查](#13-常见故障排查) |

---

## 0. 环境依赖总表

| 依赖 | 版本要求 | 服务于 |
| --- | --- | --- |
| JDK | **OpenJDK / Temurin 21** | 服务端（BeiDou-Server）、orange-wz |
| Maven | 3.8+ | 服务端、orange-wz 构建 |
| MySQL | **8.x**（低于 8 不支持） | 服务端数据库 |
| Yarn | 1.x | `gms-ui` 包管理 |
| Visual Studio | **2019** + Windows SDK 10 + 工具集 **v142** | 插件 BeiDou-ijl15 |
| IDA Pro | **8.3+（推荐 9）**，**IDA Free 不支持** | IDA MCP / REA 原生 provider |
| REA（rea-agents） | 官方要求的 Node 22/24/26 安全线 | 客户端行为调查 / 反汇编解读 MCP |
| Adobe Photoshop | 本机已安装（示例：Photoshop 2024） | Photoshop MCP 出图 |
| Node.js | **v20.15.0 LTS**（`npx` 可用） | `gms-ui`；Cursor 侧 Photoshop MCP（`npx @alisaitteke/photoshop-mcp`）；dbx MCP（`npx @dbx-app/mcp-server`） |
| Python | **3.11+** | ida-pro-mcp；部分环境的 photoshop-mcp-server |
| uv | 最新版 | ida-pro-mcp / idalib |
| Git | 任意 | 拉取源码 |
| dbx（可选） | 最新桌面端 | 数据库可视化 + MCP；仅在用户同意集成时安装 |

> 提示：服务端与 orange-wz 都要求 **Java 21**；若系统默认 Java 为 1.8，请单独安装 21 并在启动脚本里显式指定 `java.exe` 路径。  
> Node 在环境表中既服务 `gms-ui`，也服务 Cursor 的 Photoshop MCP / dbx MCP（stdio + `npx`）；勿重复安装冲突版本。

---

## 1. 组件总览

| # | 组件 | 用途 | 仓库 | 关键端口 / 产物 |
| --- | --- | --- | --- | --- |
| 1 | 服务端 BeiDou-Server | GMS083 Java 服务端（基于 Cosmic→HeavenMS 汉化优化，AGPL-3.0） | https://github.com/BeiDouMS/BeiDou-Server | 登录 **8484** / API **8686** |
| 2 | 客户端 | v083 客户端（与服务端配套发布） | 同一 Releases 页（见下） | `BeiDou-ClientV17.7z` |
| 3 | 插件 BeiDou-ijl15 | `ijl15.dll` 劫持插件（汉化 / 分辨率 / 上限突破等） | https://github.com/BeiDouMS/BeiDou-ijl15 | `out/Release/ijl15.dll` |
| 4 | IDA MCP | 让 AI 读 / 改 IDA Pro 的 MCP 服务 | https://github.com/mrexodia/ida-pro-mcp | SSE **8744** / headless **8745**（本机 Cursor 配置也可能是 HTTP 其它端口） |
| 4b | REA | 逆向调查 MCP/CLI（可挂 IDA/Ghidra/Hopper/Kuna） | https://github.com/morluto/rea（npm：`rea-agents`） | stdio MCP（`npx rea-agents` / `rea`）；原生侧常挂接 IDA MCP |
| 4c | 截图兜底 | 原端截图元素 bbox 解析（仅逻辑+IMG 不足时） | OmniParser + [OmniParser-MCP](https://github.com/cute-aaa/OmniParser-MCP)；精修 [ui-annotator](https://github.com/ytori/ui-annotator) | OmniParser HTTP + MCP stdio；layout JSON 落盘 |
| 5 | orange-wz | WZ / IMG 资源编辑器 **+ MCP 服务** | https://github.com/gujichu/orange-wz | HTTP MCP **10012–10029** |
| 6 | Photoshop MCP | 让 AI 驱动 Adobe Photoshop 绘制 / 生成客户端 UI 图 | npm：`@alisaitteke/photoshop-mcp`（Cursor）；或本机 `photoshop-mcp-server`（CodeBuddy 等） | **stdio**（无固定端口）；Cursor 工具侧标识常为 `user-photoshop` |
| 7 | dbx | 数据库可视化客户端 **+ MCP**（查表 / 执行 SQL；须用户同意后接入） | https://github.com/t8y2/dbx | **stdio**（`npx @dbx-app/mcp-server`）；权限在 DBX「设置 → MCP」 |
| 8 | NapMysqlTool | 图形化 MySQL 启停 / 多实例管理 | https://github.com/SleepNap/NapMysqlTool | Windows GUI |

**客户端下载地址**：服务端 Releases 页 `https://github.com/BeiDouMS/BeiDou-Server/releases`
（该页同时发布服务端包与客户端包；客户端命名形如 `BeiDou-ClientV17.7z`）。

---

## 2. 服务端 BeiDou-Server

**定位**：GMS v083 的 Java 服务端，模块为 `gms-server`（服务端）+ `gms-ui`（Web 前端）。

### 2.1 获取

两种方式二选一：

- **直接下载打包版（推荐新手）**：到 [Releases](https://github.com/BeiDouMS/BeiDou-Server/releases) 下载，产物命名规律：

  | 平台 | 文件 |
  | --- | --- |
  | Windows x64 | `BeiDou-Server-<版本>-x64.7z` |
  | Windows ARM64 | `BeiDou-Server-<版本>-arm64.7z` |
  | Linux x64 | `BeiDou-Server-<版本>-x64.tar.gz` |
  | Linux ARM64 | `BeiDou-Server-<版本>-arm64.tar.gz` |

  > 由 1.10 起提供 arm64 版本。部分版本附国内网盘镜像，下载前请自行核验来源。

- **源码构建**：`git clone https://github.com/BeiDouMS/BeiDou-Server.git`，需 JDK 21 + Maven。

### 2.2 环境与依赖

- JDK **21**、Maven、MySQL **8.x**。
- Web 前端 `gms-ui` 需 Node **v20.15.0** + Yarn；`gms-ui` 图片资源来自 `https://maplestory.io` 接口（需联网）。

### 2.3 启动与端口

1. 先确保 **MySQL 已启动**（可用 [NapMysqlTool](#9-napmysqltool)）。
2. 启动服务端：首次启动会**自动建库并执行初始化 SQL**，只需保证数据库可达。
3. 关键端口：

   | 用途 | 端口 |
   | --- | --- |
   | 游戏登录 | **8484** |
   | 管理 API / Swagger | **8686**（`http://localhost:8686/swagger-ui/index.html`） |

4. Web 前端（如需）：进入 `gms-ui` 目录 `yarn install` → `yarn dev`。

### 2.4 与 skill 的集成方式

- 服务端源码目录即为「当前打开项目」，遵守仓库内的 `AGENTS.md` / `CLAUDE.md` / README。
- 配置：数据库连接等运行参数按仓库 `application.yml` / 数据库配置；玩法倍率优先走库表/热更配置。
- 多语言资源：脚本与 WZ 按语言读取不同目录（如 `wz-zh-CN`、`wz-en-US`、`script-zh-CN`、`script-en-US`），改动资源时注意同步相应语言目录。

### 2.5 校验点

- [ ] `java -version` 为 21
- [ ] MySQL 8 已启动且可连接
- [ ] 服务端进程监听 8484
- [ ] Swagger 页面可打开（8686）

---

## 3. 客户端

**定位**：与上表服务端配套的 v083 客户端，从服务端 Releases 下载。

### 3.1 获取与版本对应

- 下载地址：`https://github.com/BeiDouMS/BeiDou-Server/releases`
- 命名规律：`BeiDou-ClientV<序号>.7z`，序号序列为 **V11 → V12 → V13 → V14 → V15 → V16.1 → V17**。
- **并非每个服务端版本都配新客户端**（例如某版服务端直接复用上一版客户端），以下载页说明为准。
- 补丁包：
  - `1.10.1` 为**客户端补丁**：解压后替换到**客户端根目录**即可；
  - `1.8.1` 为补丁包：直接覆盖对应服务端与客户端版本。

### 3.2 使用

1. 解压客户端包到独立目录（如 `...\BeiDou-ClientV17`）。
2. 按需替换/加装插件（见 [第 4 节](#4-插件-beidou-ijl15)）。
3. 网络指向本地服务端（登录端口 **8484**）。

### 3.3 与 skill 的集成方式

- 客户端资源目录（`Data\*.img`、WZ 等）的修改**必须走 MCP**（见 [第 6 节](#6-orange-wz资源修改器--mcp)），禁止文件系统裸拷 `.img`。
- 插件产物（`ijl15.dll`）修改后须同步到客户端目录（见第 4 节）。

---

## 4. 插件 BeiDou-ijl15

**定位**：`ijl15.dll` 劫持 DLL（v83 客户端），提供汉化、自由分辨率、属性上限突破、BossHP 百分比、免密等能力；继承上游 v1 分支单独开发（AGPL-3.0）。

### 4.1 获取

```bash
git clone https://github.com/BeiDouMS/BeiDou-ijl15.git
```

### 4.2 环境与构建

| 项 | 要求 |
| --- | --- |
| IDE | Visual Studio **2019** |
| SDK | Windows SDK **10** |
| 平台工具集 | **v142** |
| 构建配置 | **Release x86**（必须） |

用 VS 打开解决方案（`ezorsia.sln`），选择 **Release / x86** 生成；产物在 `out/Release/ijl15.dll`。

### 4.3 旧插件部署示例（仅在已授权且目标未占用时）

1. 把客户端**原有的** `ijl15.dll` 重命名为 `2ijl15.dll`（保留原文件）。
2. 把新编译出的 `ijl15.dll` 拷贝到客户端根目录。
3. 把插件项目根目录下的 **`config.ini`** 一并拷贝到客户端根目录（具体配置都在 `config.ini`）。

### 4.4 与 skill 的集成方式

- 修改插件前必须用 **IDA MCP** 定位函数 / xref / 结构 / 字符串（见第 5 节），禁止凭记忆编造偏移与签名。
- 中文老客户端 narrow 文本多为 **GBK**，禁止用 UTF-8 源字面量直出 UI。
- 构建后在隔离环境核对产物。正式同步另核目标、授权、备份与回滚，不因占用结束用户进程。

### 4.5 校验点

- [ ] 方案以 Release x86 生成成功
- [ ] 客户端根目录存在新 `ijl15.dll`、被改名的 `2ijl15.dll` 与 `config.ini`
- [ ] 客户端可正常进入登录界面

---

## 5. IDA MCP（ida-pro-mcp）

**定位**：把 IDA Pro 暴露为 MCP 服务，让 AI 执行反编译 / 交叉引用 / 改名 / 补丁等逆向操作。

### 5.1 前置条件

| 项 | 要求 |
| --- | --- |
| IDA Pro | **8.3+，推荐 9**；**IDA Free 不支持** |
| Python | **3.11+**（用 `idapyswitch` 切到最新） |
| 其它 | 全局激活 **idalib**，并安装 **uv** |

激活 idalib（示例）：

```bash
# Windows
uv run "C:\Program Files\IDA Professional 9.3\idalib\python\py-activate-idalib.py"
# macOS
uv run "/Applications/IDA Professional 9.3.app/Contents/MacOS/idalib/python/py-activate-idalib.py"
# Linux
uv run "/path/to/idapro-9.3/idalib/python/py-activate-idalib.py"
```

### 5.2 安装

```bash
pip install https://github.com/mrexodia/ida-pro-mcp/archive/refs/heads/main.zip
ida-pro-mcp --install
```

> 安装后需**完全重启 IDA 与 MCP 客户端**（部分客户端常驻托盘，需彻底退出）。GUI 插件方式已被官方标记为弃用趋势，推荐 idalib-mcp。

### 5.3 客户端接入（按客户端三选一）

- **Claude Code**：
  ```bash
  claude plugin marketplace add mrexodia/claude-marketplace
  claude plugin install ida-pro-mcp@mrexodia
  ```
- **Codex**：
  ```bash
  codex plugin marketplace add mrexodia/codex-marketplace
  codex plugin add ida-pro-mcp@mrexodia
  ```
- **通用 MCP 客户端（含 CodeBuddy / Cursor 等）**：执行
  ```bash
  ida-pro-mcp --config
  ```
  得到 JSON 配置后，手动粘贴到对应客户端的 MCP 配置中（见 [第 10 节](#10-mcp-客户端配置模板)）。

### 5.4 运行方式

```bash
# 带 UI 的 SSE 服务
uv run ida-pro-mcp --transport http://127.0.0.1:8744/sse

# 无头（headless）模式：需先激活 idalib
uv run idalib-mcp --host 127.0.0.1 --port 8745 path/to/executable
uv run idalib-mcp --host 127.0.0.1 --port 8745     # 先起服务，之后用 idb_open(...) 打开文件
uv run idalib-mcp --stdio                          # stdio 客户端
```

### 5.5 与 skill 的集成方式

- headless 模式下，**每次工具调用必须显式携带 `database` 参数**（值为 `idb_open` 返回的 session id，不接受文件路径）。
- **进制转换一律使用 `int_convert` 工具**，不要让模型自行换算。
- 结论必须以反汇编 / 反编译与脚本推导为据；混淆代码应先脱壳再分析。

### 5.6 校验点

- [ ] `ida-pro-mcp --config` 能输出配置
- [ ] MCP 客户端中能看到 IDA 工具
- [ ] 能成功打开一个 `.exe` / `.dll` 并反编译

### 5.7 REA（rea-agents）

**定位**：[REA](https://github.com/morluto/rea)（Reverse Engineer Anything）把逆向能力以 MCP/CLI 交给 Agent：调查本机二进制行为、反编译/汇编取证，并返回**带证据与局限**的结论。对冒险岛客户端，推荐 **REA + IDA provider**，与直接调用 `ida-pro-mcp` 互补：

- **REA**：先读懂「原生怎么做」（调查叙事、证据链）  
- **IDA MCP**：再钉死地址 / xref / 改名 / 补丁前校对  
- **orange-wz**：交叉验证 UI / 动画 IMG 节点  

#### 安装与接入

```bash
# 一次性注册到 Cursor 等 Agent（会改 MCP 配置，先审阅 diff）
npx rea-agents setup

# 或全局安装 CLI
npm install --global rea-agents
rea --help
rea update
```

挂接已有 IDA MCP（概念配置，路径按本机替换；细则见上游 `docs/ida-provider.md`）：

```bash
# 指向上游 IDA MCP 注册 JSON
set REA_IDA_MCP_CONFIG=C:\path\to\ida-mcp.json
set REA_ANALYSIS_PROVIDER=ida
```

> Windows 大客户端分析前：先在 IDA 里打开**已分析/已命名**的 IDB，再让 REA/Agent 提问；不要对未分析的裸 `MapleStory.exe` 空转。

#### 提高 MapleStory 解读质量（建议）

| 手段 | 说明 |
| --- | --- |
| 预命名 IDB | 使用带 `CInPacket`/`COutPacket`、OnPacket、`CUI*` 等命名的 IDB，显著优于空白库 |
| IDC / 命名脚本 | 批量识别 Decode/Encode 后再问业务问题 |
| GBK 字符串锚点 | 中文 UI 文案按 GBK 检索，定位窗体类 |
| 封包辅助插件 | SpiritIDAPlugin / MaplePacketPuller 抽包结构，结果进 `evidence/` |
| IMG 交叉验证 | 逻辑结论必须用 orange-wz 核对 UI/Effect 帧与 UOL |
| 超时与体积 | 大 exe 提高 provider 启动超时；确保 IDB 分析完成 |
| 证据归档 | 反编译摘要写入 `docs/features/<功能>/evidence/`，跨会话复用 |
| 开源服仅作假说 | HeavenMS 等逻辑须经本机客户端证据校准 |

#### 校验点

- [ ] `npx rea-agents setup` 后 Cursor MCP 可见 REA 工具
- [ ] `REA_ANALYSIS_PROVIDER=ida` 且能对已打开 IDB 反编译
- [ ] 一次「对照原生 UI/逻辑」任务能产出解析摘要（含局限）并落入 `evidence/`

### 5.8 截图兜底（OmniParser）

**定位**：冒险岛客户端**无 DOM**，当 REA/IDA/IMG 主路径仍对不上时，用纯视觉从**原端正确截图**采集元素位置。参见主技能「客户端 UI 子窗排查」。

| 档位 | 仓库 | 作用 |
| --- | --- | --- |
| 首选自动 | [microsoft/OmniParser](https://github.com/microsoft/OmniParser) + [cute-aaa/OmniParser-MCP](https://github.com/cute-aaa/OmniParser-MCP) | 截图 → 元素列表 + bbox；Cursor 经 MCP 调用 |
| 精修 | [ytori/ui-annotator](https://github.com/ytori/ui-annotator) | 像素风小控件漏检时手动画框，导出 JSON 覆盖 layout |

#### 安装要点（概念）

1. 按官方文档安装 OmniParser（建议 GPU；CPU 可用但慢），启动 `omniparserserver`（常见本机 HTTP，如 `127.0.0.1:8010`）。  
2. 克隆 OmniParser-MCP，在 `~/.cursor/mcp.json` 增加 stdio 项，设置 `OMNIPARSER_API_URL` 指向上述服务（路径按本机替换）：

```json
"omniparser": {
  "command": "python",
  "args": ["D:\\tools\\OmniParser-MCP\\omniparser_mcp.py"],
  "env": {
    "OMNIPARSER_API_URL": "http://127.0.0.1:8010"
  }
}
```

3. 重载 MCP 后应能看到 `parse_screen` / `omniparser_status`（以该仓库当前 schema 为准）。  
4. ui-annotator：本地打开截图手标，导出 JSON 后按 skill 的 `layout-*.json` 约定写入功能 `notes/`。

#### 与产物目录

```text
docs/features/<功能名>/
  evidence/screens/     # 原端 1x 正确截图（勿反复覆盖无版本）
  notes/layout-*.json   # 一次解析多次复用；含 bbox_norm / wz_hint / why_fallback
```

#### 截图定位记录

调用 `parse_screen` 前量原图，按真实宽高传 `image_size`。原始 `px_xyxy` 为两角坐标，转成下例的 `bbox_px` 时按 `[x1, y1, x2-x1, y2-y1]` 记录，归一化坐标按原图宽高计算。OCR 或手工修正另注来源。分辨率、版本、皮肤或缩放变化时重新核对。

```json
{
  "schema_version": 1,
  "source": "screenshot-fallback",
  "client": { "version": "v083", "scale": "1x", "window": "CUIStatusBar" },
  "image": { "path": "evidence/screens/statusbar.png", "width_px": 1024, "height_px": 768 },
  "parser": { "tool": "omniparser-mcp", "refined_by": null },
  "why_fallback": "IMG origin 与实机关闭钮相对位置不一致，原因未明",
  "elements": [
    {
      "id": "e1",
      "name": "btClose",
      "type": "button",
      "bbox_norm": [0.91992, 0.04036, 0.04980, 0.04948],
      "bbox_px": [942, 31, 51, 38],
      "wz_hint": "UI/StatusBar.img/.../BtClose",
      "content": ""
    }
  ]
}
```

#### 校验点

- [ ] OmniParser 服务 `/probe/` 或 MCP `omniparser_status` 正常  
- [ ] 对一张客户端截图能返回元素 bbox  
- [ ] 结果已写入 `notes/layout-*.json`，且 notes 写明为何启用截图兜底  

---

## 6. orange-wz（资源修改器 + MCP）

**定位**：WZ / IMG 资源编辑器，附带 **HTTP MCP 服务**，用于 `load → copy/paste → save` 的安全资源改写。**禁止**用 `Copy-Item` / `robocopy` 裸拷 `.img`。

### 6.1 获取与构建

```bash
git clone https://github.com/gujichu/orange-wz.git
cd orange-wz
# 需要 Java 21 + Maven（仓库自带 mvnw）
./mvnw -DskipTests package        # Windows: mvnw.cmd -DskipTests package
```

构建产物为 `target/` 下的 `OrzRepacker.jar`（或加密版 `OrzRepacker-encrypted.jar`），构建过程会一并复制 JRE 到 `target/jre`。

### 6.2 启动 MCP

```bat
:: Windows（推荐，自动挑空闲端口并写状态）
ensure-mcp.bat
:: 或
powershell -File ensure-mcp.ps1
```

### 6.3 端点解析（重要）

端口**不固定**，从 **10012 起自动顺延（10012–10029）**。请按以下优先级解析实际端点：

1. `mcp-runtime/endpoint.json` — 首选（字段 `url` 或 `port`）
2. `mcp-runtime/active-port.txt` — 纯端口号
3. 都缺失时回退 `http://127.0.0.1:10012/mcp`

`ensure-mcp.ps1` 可自动同步 `~/.cursor/mcp.json` 中的 `orange-wz` 项。启动参数等价于：

```bat
java -Xmx8g -XX:+UseG1GC -Dorange.gui.enabled=false -Dorange.mcp.http.enabled=true ^
     -Dserver.port=<端口> -javaagent:<jar> -jar <jar>
```

（可用环境变量 `ORANGE_WZ_XMX` 调整堆大小，默认 8g。）

### 6.4 与 skill 的集成方式

- WZ / IMG / XML / 密钥操作优先走本 MCP；改前查询 / dry-run，批量优于逐节点。
- 先从独立副本加载并查询，修改后 `save_as` 到不同输出，跨版本按仓规显式转换。仅释放本轮独占会话，目标格式复读并经隔离客户端验证。确认部署授权、无占用且可回滚后才原子替换 live。
- **禁止** `save_as` 回写与 loaded 根相同的路径（会破坏 live）。
- 图标建议默认 **ARGB4444**；`config.ini` 不要带 UTF-8 BOM。
- 只改 `Item` 不改 `String` / `Character` 会出现「无名称 / 无外观 / 穿不上」，须做双端同步。

### 6.5 校验点

- [ ] Maven 构建成功，`target/*.jar` 存在
- [ ] `ensure-mcp` 返回 `OK`
- [ ] `mcp-runtime/endpoint.json` 指向可用端口
- [ ] MCP 客户端可列出 orange-wz 工具

---

## 7. Photoshop MCP

**定位**：通过 MCP 驱动本机 **Adobe Photoshop**，供 AI 打开参考图、生成/绘制客户端 UI 位图、预览与导出。绘制规范见 [ui-photoshop.md](ui-photoshop.md)。

> 下文路径与配置片段来自本机实测（可按自己机器改 `PHOTOSHOP_PATH` / 可执行文件路径）。不同 Agent 客户端可能用**不同** Photoshop MCP 包，以各自 `mcp.json` 为准。

### 7.1 前置条件

| 项 | 要求 |
| --- | --- |
| Adobe Photoshop | 本机已安装并可手动启动（示例路径见下） |
| Node.js + `npx` | Cursor 使用 `@alisaitteke/photoshop-mcp` 时需要 |
| 或 Python 侧 MCP server | CodeBuddy 等可能直接跑 `photoshop-mcp-server.exe` |
| Agent MCP 开关 | 对应客户端已启用该 MCP，且工具列表可见 |

示例本机 Photoshop 可执行文件（Cursor `PHOTOSHOP_PATH`）：

```text
D:\software\Photoshop 25.12.4\Adobe Photoshop 2024\Photoshop.exe
```

出图前建议先**手动打开 Photoshop**（或确认 MCP 能拉起进程），再在对话里 `photoshop_ping`。

### 7.2 路径与命名对照（本机）

| 用途 | 路径 / 名称 |
| --- | --- |
| Cursor MCP 配置 | `%USERPROFILE%\.cursor\mcp.json`（即 `~/.cursor/mcp.json`） |
| CodeBuddy MCP 配置 | `%USERPROFILE%\.codebuddy\mcp.json` |
| Cursor 配置内 server 键名 | `photoshop` |
| Cursor 运行时 / 工具侧标识 | `user-photoshop`（见项目 MCP 描述符 `SERVER_METADATA.json` 的 `serverIdentifier`） |
| Cursor 工具描述符目录（本仓库工作区示例） | `%USERPROFILE%\.cursor\projects\e-project-xiaoye-maplestory-dev\mcps\user-photoshop\` |
| 描述符内元数据 | 同目录 `SERVER_METADATA.json`（`serverName`: `photoshop`） |
| 服务说明 | 同目录 `INSTRUCTIONS.md` |
| 单工具 schema | 同目录 `tools\photoshop_*.json`（**调用前必读**） |

> 换工作区时，Cursor 的 `projects\<slug>\mcps\` 目录名会变；以当前打开项目对应的 `mcps\user-photoshop\` 为准。

### 7.3 接入方式（stdio）

Photoshop MCP 在本机为 **stdio**（`command` + `args`），**不是** HTTP 固定端口（与 orange-wz / 部分 IDA 配置不同）。

#### Cursor（本机实测）

文件：`~/.cursor/mcp.json`，`mcpServers.photoshop` 片段：

```json
{
  "mcpServers": {
    "photoshop": {
      "command": "npx",
      "args": ["-y", "@alisaitteke/photoshop-mcp"],
      "env": {
        "LOG_LEVEL": "1",
        "PHOTOSHOP_PATH": "D:\\software\\Photoshop 25.12.4\\Adobe Photoshop 2024\\Photoshop.exe"
      }
    }
  }
}
```

说明：

- 包名：`@alisaitteke/photoshop-mcp`（经 `npx -y` 拉取/执行）
- 必须把 `PHOTOSHOP_PATH` 改成你机器上真实的 `Photoshop.exe`
- 与同文件中的 `orange-wz`、`ida-pro-mcp` 并列即可（本机 Cursor 的 IDA 为 HTTP `http://127.0.0.1:13337/mcp`）

#### CodeBuddy（本机实测，另一套实现）

文件：`~/.codebuddy/mcp.json`：

```json
{
  "mcpServers": {
    "photoshop": {
      "command": "C:\\Users\\11036\\AppData\\Local\\Programs\\Python\\Python314\\Scripts\\photoshop-mcp-server.exe",
      "args": [],
      "env": {}
    }
  }
}
```

说明：走本机 Python Scripts 下的 `photoshop-mcp-server.exe`，路径随 Python 安装位置变化；接入前请确认该 exe 存在。

#### 通用注意

- 改完 `mcp.json` 后通常需**重载 MCP / 重启 Agent 客户端**，工具列表才会出现 `photoshop_*`
- 勿把 Cursor 的 `npx` 配置与 CodeBuddy 的 exe 配置混当成同一进程；两边可同时存在，但各自独立

### 7.4 会话用法（与 UI 规范配合）

绘制规范全文：[ui-photoshop.md](ui-photoshop.md)；布局校验：[ui-layout-qa.md](ui-layout-qa.md)。**推荐：先读 ui-photoshop 的交互剧本（§1）、prompt 模板（§7）、状态派生（§9）、组件化/PSD（§10）与布局（§15）**，再调 MCP。

工具链侧最短流程：

```text
1. 确认 Photoshop 已安装且（建议）已启动
2. 确认 MCP 已加载（Cursor 工具侧常见标识 user-photoshop）
3. 会话首次：photoshop_ping
4. 调用具体工具前：读取 mcps/user-photoshop/tools/<工具名>.json schema
5. 样式裁决 → 路径/样板 → 按模板生成 normal → PS 派生其它态
6. 需要时：photoshop_get_capabilities / photoshop_open_image / photoshop_generate_image …
7. 有意义改动后：photoshop_get_preview 自检（对照 ui-photoshop §13）
8. 导出整理到 docs/features/<功能名>/ui/<组件>/vN/ + manifest.md
9. 需入库时按 §6.4 隔离改写和验收，禁止裸拷 .img
```

### 7.5 与 skill 的集成方式

- 主规范门禁：见 [SKILL.md](SKILL.md)第 16 条
- 按目标版本和参考图用途选样式、样板库、版本目录 `v1→v2→v3…`、normal→派生多状态、Layout Contract / 对齐验收、验收清单：见 [ui-photoshop.md](ui-photoshop.md)、[ui-layout-qa.md](ui-layout-qa.md)
- 允许 AI 完整生成 **normal**，其它态优先规则派生；必须预览自检，避免「一眼 AI」观感

### 7.6 校验点

- [ ] Adobe Photoshop 可手动启动；`PHOTOSHOP_PATH`（若使用）指向真实 `Photoshop.exe`
- [ ] `~/.cursor/mcp.json`（或 CodeBuddy 对应文件）中存在 `photoshop` 项且配置正确
- [ ] Agent 中能看到 Photoshop 相关工具（Cursor 描述符目录存在 `mcps/user-photoshop/tools/`）
- [ ] `photoshop_ping` 成功
- [ ] 能 `photoshop_get_preview` 或打开一张图做冒烟

---

## 8. dbx（数据库可视化 + MCP）

**定位**：轻量跨平台数据库客户端（[t8y2/dbx](https://github.com/t8y2/dbx)），支持 MySQL 等 100+ 数据源；提供独立 **MCP Server**，让 AI 经已配置的连接查表 / 执行 SQL。官方说明：[MCP 集成文档](https://dbxio.com/cn/docs/mcp)。

> 按 [数据库操作与 dbx MCP](SKILL.md#数据库操作与-dbx-mcp) 核对已有授权和通道。仅在明确要求接入时安装或修改对应配置。默认只读，DDL/DML 另核明确授权。

### 8.1 前置条件

| 项 | 要求 |
| --- | --- |
| 用户同意 | 本会话已明确选择「集成 dbx」（选项 A） |
| Node.js + `npx` | Cursor 用 `npx @dbx-app/mcp-server` 时需要（与 Photoshop MCP 共用 Node） |
| 或原生 MCP 二进制 | 可选：官方 `install-mcp` 脚本装到 `~/.dbx/bin`（见下） |
| MySQL 8 等目标库 | 服务端库已启动且账号可用（可用 [§9 NapMysqlTool](#9-napmysqltool)） |
| DBX 桌面端 | 至少完成一次连接配置；MCP 权限在「设置 → MCP」管理 |

### 8.2 获取桌面端（下载）

官方入口：[Releases](https://github.com/t8y2/dbx/releases/latest) / 仓库 README「安装」。

| 平台 | 方式 |
| --- | --- |
| Windows | `winget install t8y2.dbx`；或 Scoop：`scoop bucket add dbx https://github.com/t8y2/scoop-bucket` → `scoop install dbx`；或下载 Releases 安装包 / 便携版 |
| macOS | `brew install --cask dbx` |
| Linux | Flatpak 等（见官方 README） |

安装后：在 DBX 中添加本机 MySQL 连接（服务端库），并到 **设置 → MCP** 配置连接 allowlist；建议默认 **只读（`read_only`）**。档位机器可读值：`read_only` / `safe_write` / `high_risk_write`。

### 8.3 接入 MCP（写入全局 Cursor 配置）

MCP Server **独立于**桌面端分发；装桌面端不会自动带上 MCP 可执行文件。仅当用户选择全局 Cursor 集成且桌面端就绪时，将适用片段合入配置并保留其他 server。

| 用途 | 路径 |
| --- | --- |
| Cursor 全局（首选） | `~/.cursor/mcp.json`（即 `%USERPROFILE%\.cursor\mcp.json`） |
| CodeBuddy（若使用） | `~/.codebuddy/mcp.json` |
| 配置内 server 键名 | `dbx` |

#### 推荐（npx，与官方 README 一致）

```json
{
  "mcpServers": {
    "dbx": {
      "command": "npx",
      "args": ["-y", "@dbx-app/mcp-server"]
    }
  }
}
```

#### Windows 便携版（须设数据目录）

便携版请将 `DBX_DATA_DIR` 指向 `DBX.exe` 同级的 `data` 目录（含 `dbx.db` 的文件夹）：

```json
{
  "mcpServers": {
    "dbx": {
      "command": "npx",
      "args": ["-y", "@dbx-app/mcp-server"],
      "env": {
        "DBX_DATA_DIR": "D:\\path\\to\\DBX\\data"
      }
    }
  }
}
```

#### 可选：原生 MCP 安装（无需长期依赖 npx）

```powershell
# Windows
irm https://dbxio.com/install-mcp.ps1 | iex
```

```bash
# macOS / Linux
curl -fsSL https://dbxio.com/install-mcp | sh
```

脚本将二进制装到 `~/.dbx/bin` 并打印各客户端配置；GUI 客户端请使用输出中的**绝对路径**（不要写 `~` 或裸命令 `dbx-mcp`）。亦可用 `brew install t8y2/tap/dbx-mcp`。

#### DBX Web / Docker

若连的是 Web 后端，在 `env` 中设置 `DBX_WEB_URL`（及必要时 `DBX_WEB_PASSWORD`），见[官方 MCP 文档](https://dbxio.com/cn/docs/mcp)。

注入后：提示用户**重载 MCP / 重启 Cursor**；调用前读工作区 `mcps/` 下 dbx 工具 schema（若已出现）。

> 权限与连接范围以 **DBX 设置 → MCP** 为准；客户端 `mcp.json` 通常不必再写权限环境变量。旧变量 `DBX_MCP_ALLOW_WRITES=0` 仅在中央策略首次保存前作为只读限制，**不能**用来开启写入。

### 8.4 与 skill 的集成方式

- 通道选择、配置和写库授权：见 [SKILL.md](SKILL.md)「数据库操作与 dbx MCP」与门禁 17。
- **工具能力 ≠ 授权**：即使 DBX 侧已是 `safe_write` / `high_risk_write`，AI 仍须对本次 DDL/DML 取得用户明确同意。
- 用户选「自备数据库 MCP」时：不安装 dbx；等用户启用后按其 schema 调用，同样遵守只读默认。
- 查询摘要可写入产物 `evidence/`，须脱敏。

### 8.5 校验点

- [ ] 用户已同意集成 dbx（或已明确使用自备 DB MCP）
- [ ] DBX 桌面端已安装，且已配置目标库连接
- [ ] DBX「设置 → MCP」allowlist / 档位符合预期（建议默认只读）
- [ ] `~/.cursor/mcp.json` 存在 `dbx` 项（npx 或原生绝对路径）
- [ ] 重载后 Agent 可见 dbx 相关工具；能列出连接或执行只读 `SELECT 1`

---

## 9. NapMysqlTool

**定位**：Windows 图形化 MySQL **启停 / 多实例管理**工具（含导入导出、异常关机「修复」功能，MIT）。

### 9.1 获取

到 [Releases](https://github.com/SleepNap/NapMysqlTool/releases) 下载**完整包**（默认分支 3.x）。

### 9.2 运行前提（缺一不可）

必须保留下述完整结构，**只下载 `NapMysqlTool.exe` 会启动失败**：

| 文件 / 目录 | 说明 |
| --- | --- |
| `NapMysqlTool.exe` | 主程序 |
| `jre/` | Java 运行环境 |
| `mysql-5.7.44-winx64/` | MySQL 5.7 |
| `mysql-8.0.39-winx64/` | MySQL 8.0 |
| `mysql-lib/` | MySQL 依赖库（含 VC++ 运行库） |

双击 `NapMysqlTool.exe` 即可，UI 中按实例启动 / 停止。

### 9.3 注意事项

- 若机器上已有 MySQL 注册为开机自启服务并占用 **3306**，需先关闭该服务自启。
- 异常关机导致 MySQL 起不来时，用「扩展功能 → 修复」。

### 9.4 校验点

- [ ] 完整包齐全（五个部分都在同一目录）
- [ ] 3306 无冲突
- [ ] UI 可启动 MySQL，服务端能连上（服务端要求 **MySQL 8**）

---

## 10. MCP 客户端配置模板

以下为通用 `mcpServers` 片段，按客户端写入对应配置文件。可与第 5–8 节各工具配置合并为同一文件。

### 10.1 CodeBuddy

文件：`~/.codebuddy/mcp.json`

```json
{
  "mcpServers": {
    "orange-wz": {
      "type": "http",
      "url": "http://127.0.0.1:10012/mcp"
    },
    "photoshop": {
      "command": "C:\\Users\\<你>\\AppData\\Local\\Programs\\Python\\Python314\\Scripts\\photoshop-mcp-server.exe",
      "args": [],
      "env": {}
    },
    "dbx": {
      "command": "npx",
      "args": ["-y", "@dbx-app/mcp-server"]
    }
  }
}
```

> `photoshop` 的 `command` 以本机实际 exe 为准（见 [7.3](#73-接入方式stdio)）。`dbx` 仅在用户同意集成后写入；便携版加 `DBX_DATA_DIR`（见 [8.3](#83-接入-mcp写入全局-cursor-配置)）。

### 10.2 Cursor

文件：`~/.cursor/mcp.json`

本机完整结构示例（含 orange-wz / IDA / Photoshop / dbx；端口与路径请按本机改；`dbx` 仅在用户同意后添加）：

```json
{
  "mcpServers": {
    "orange-wz": {
      "type": "http",
      "url": "http://127.0.0.1:10012/mcp"
    },
    "ida-pro-mcp": {
      "type": "http",
      "url": "http://127.0.0.1:13337/mcp"
    },
    "photoshop": {
      "command": "npx",
      "args": ["-y", "@alisaitteke/photoshop-mcp"],
      "env": {
        "LOG_LEVEL": "1",
        "PHOTOSHOP_PATH": "D:\\software\\Photoshop 25.12.4\\Adobe Photoshop 2024\\Photoshop.exe"
      }
    },
    "dbx": {
      "command": "npx",
      "args": ["-y", "@dbx-app/mcp-server"]
    }
  }
}
```

### 10.3 Claude Code

```bash
claude mcp add --transport http orange-wz http://127.0.0.1:10012/mcp
```

Photoshop / dbx 若用 stdio，按 Claude Code 文档用 `command`/`args` 方式添加，勿硬套 HTTP。dbx 示例：`claude mcp add --transport stdio dbx -- npx -y @dbx-app/mcp-server`（以当前 Claude Code 文档为准）。

### 10.4 IDA MCP 配置

通用客户端执行 `ida-pro-mcp --config` 生成，再把输出片段并入上面的 `mcpServers`。本机 Cursor 也可能已是 HTTP 形式（如 `http://127.0.0.1:13337/mcp`）。

> ⚠️ orange-wz 的 `url` 端口请以 `mcp-runtime/endpoint.json` 为准，上例 10012 仅为默认回退值。Photoshop / dbx 为 stdio，无 url 端口。

---

## 11. 推荐启动顺序

以下仅为旧 BeiDou 环境示例。

```text
1. 启动 MySQL（NapMysqlTool 或系统服务），确认 3306 可用、MySQL 8
2. 启动服务端 BeiDou-Server，确认监听 8484 / 8686
3. 启动 orange-wz MCP（ensure-mcp），确认 endpoint.json 端口可用
4. 启动 IDA（如需逆向），确认 ida-pro-mcp 已装载；对照/原生还原时一并确认 REA MCP 可用且 provider=ida
5. 需画客户端 UI 时：启动 Adobe Photoshop，确认 photoshop MCP 已加载（Cursor：user-photoshop）
6. 需查 / 验库内数据时：确认用户已抉择通道；若用 dbx，启动 DBX 桌面端并确认 mcp.json 已注入 dbx
7. 启动游戏客户端，指向本地服务端
8. 在 AI 客户端中确认 MCP 工具列表齐全（含 REA（若已装）、ida、orange-wz、photoshop_*；若已接入则含 dbx）
```

---

## 12. 工具链就绪检查清单

仅核对本次需要的组件。本机 XiaoYe 按当前项目配置及进程归属检查，勿用旧端口或旧服务代替。

- [ ] JDK 21 可用（服务端 / orange-wz）
- [ ] Maven 可用
- [ ] MySQL 8 已启动（NapMysqlTool 完整包可用）
- [ ] Node v20.15.0 + Yarn（如需 `gms-ui`）；Cursor Photoshop / dbx MCP 时 `npx` 可用
- [ ] Visual Studio 2019 + SDK10 + v142（如需编译插件）
- [ ] IDA Pro 8.3+/9 + Python 3.11+ + uv + idalib 已激活（如需逆向）
- [ ] `ida-pro-mcp` 已接入，且 MCP 客户端已装载
- [ ] （推荐）REA（`rea-agents`）已 setup；对照/原生还原时 `REA_ANALYSIS_PROVIDER=ida` 可用
- [ ] （可选兜底）OmniParser 服务 + OmniParser-MCP 已接入；截图 layout 约定已理解
- [ ] orange-wz 已构建，`ensure-mcp` 返回 OK，端点已写入 MCP 客户端配置
- [ ] Adobe Photoshop 可启动；`~/.cursor/mcp.json`（或 CodeBuddy）中 `photoshop` 配置正确；`photoshop_ping` 可用
- [ ] （可选）用户已同意并接入 dbx：桌面端已连目标库；`mcp.json` 有 `dbx`；DBX「设置 → MCP」为预期档位（建议只读）
- [ ] 服务端 8484 / API 8686 可达
- [ ] 客户端可启动并连接本地服务端

---

## 13. 常见故障排查

| 现象 | 可能原因 | 处理 |
| --- | --- | --- |
| 服务端起不来 | 系统 Java 非 21 | 安装 JDK 21 并在启动脚本指定 `java.exe` |
| 服务端连不上库 | MySQL 未启动 / 非 8.x | 用 NapMysqlTool 启动 MySQL 8，确认 3306 |
| `gms-ui` 依赖装不上 | Node 版本不对 | 使用 Node v20.15.0 LTS |
| 插件客户端崩溃 | 用了 v2 分支 / 非 Release x86 | 用继承 v1 的分支，Release x86 构建 |
| 插件未生效 | `config.ini` 未拷入客户端 | 补齐 `ijl15.dll` + `config.ini`，原 dll 改名 `2ijl15.dll` |
| IDA 工具看不到 | 未重启 / 未接 MCP | 彻底重启 IDA 与客户端；用 `--config` 核对配置 |
| headless 调用报错 | 未带 `database` | 每次调用显式传 session id |
| MCP 客户端连不上 orange-wz | 端口变了 | 读 `endpoint.json` / `active-port.txt` 更新 url |
| `.img` 改写后客户端报错 | 裸拷 / 回写 loaded 根 | 改走 MCP `load → copy/paste → save_as → 替换` |
| 道具无名称 / 穿不上 | 只改 Item 未同步 String/Character | 用 `analyze_resource_links` 做双端同步 |
| NapMysqlTool 启动失败 | 缺 jre / mysql 目录 | 下载完整包，五个部分齐全 |
| Photoshop 工具列表看不到 | `mcp.json` 未配 / 未重载 MCP | 检查 `~/.cursor/mcp.json` 的 `photoshop`；重载或重启 Cursor；确认 `mcps/user-photoshop/` 描述符存在 |
| `photoshop_ping` 失败 / 连不上 PS | Photoshop 未开或路径错 | 手动启动 PS；核对 `PHOTOSHOP_PATH` 指向真实 `Photoshop.exe` |
| `npx` 拉包失败 | 无 Node / 网络受限 | 安装 Node LTS；必要时配置 npm 镜像后再试 |
| CodeBuddy 与 Cursor 行为不一致 | 两边 MCP 实现不同 | 分别读各自 `mcp.json`，勿混用 command 路径 |
| 生成图不像原生 | 未遵 UI 规范 | 按 [ui-photoshop.md](ui-photoshop.md) 用模板约束 prompt、组件化拼装、先 normal 再派生、对照样板与 §13 验收 |
| 控件偏出底板/不对齐 | 无 Layout Contract 或未过布局 QA | 按 [ui-layout-qa.md](ui-layout-qa.md) 写 regions/overlays/sibling_rules，preview + PASS/FAIL 表修正 |
| dbx 工具列表看不到 | 未注入 / 未重载 / 用户未同意 | 确认用户已选集成 dbx；检查 `~/.cursor/mcp.json` 的 `dbx`；重载 MCP |
| dbx 无连接 / 查不到库 | 桌面端未配连接或 allowlist 未放行 | 在 DBX 添加连接；「设置 → MCP」放行该连接 |
| Windows 便携版 MCP 读不到数据 | 未设 `DBX_DATA_DIR` | 指向 `DBX.exe` 同级 `data` 目录（含 `dbx.db`） |
| AI 拒绝执行 INSERT/UPDATE 等 | skill 硬安全门禁 | 须用户明确同意本次 DDL/DML；「查一下」不等于写库授权 |

---

## 延伸阅读

- [SKILL.md](SKILL.md) — 开发规范主体（门禁 / 计划 / 闭环 / 数据库操作与 dbx MCP）
- [checklist.md](checklist.md) — 交付检查清单
- [feature-doc-template.md](feature-doc-template.md) — 功能实现逻辑文档模板
- [ui-photoshop.md](ui-photoshop.md) — 客户端 UI 绘制规范（交互剧本 / 样板 / 模板 / 状态派生 / 布局§15 / 验收入库）
- [ui-layout-qa.md](ui-layout-qa.md) — 布局契约与色区/安全区/对齐校验
- `maplestory-ui-layout-qa` — 布局校验独立 skill
- [t8y2/dbx](https://github.com/t8y2/dbx) — dbx 仓库与官方 MCP 说明
- [DBX MCP 文档](https://dbxio.com/cn/docs/mcp) — 安装与客户端配置
