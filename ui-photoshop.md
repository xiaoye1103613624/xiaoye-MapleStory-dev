# 客户端 UI 绘制规范（Photoshop MCP）

> 本文件是 `xiaoye-maplestory-dev` skill 的 **reference 文档**（按需加载）。
> 绘制 / 重绘 / 生成冒险岛客户端 UI 图时**必读**；目标是完整还原原生观感，或按用户确认的参考图样式出图。

相关：工具接入路径与配置见 [toolchain.md §7 Photoshop MCP](toolchain.md#7-photoshop-mcp)；入库走 orange-wz（禁止裸拷 `.img`）。

---

## 0. 何时使用

下列任务按需查阅本规范。完整分层出图使用 Photoshop MCP 工作流。仅需检查、效果图或扩图时，按目标选工具并交付相应预览，跳过无关的 PSD 和入库步骤。

- 新增 / 修改客户端窗体、按钮、页签、图标底板、边框等 **UI 位图**
- 「按原生样式画」「重绘这张图」「生成背包/技能/键盘… UI」
- 需要把生成图写入 `UI*.img` / 相关 WZ 节点

---

## 1. Agent 交互剧本（出图闭环）

以下为完整分层出图流程。先看用户素材、目标版本的原生资源和实际窗口，不要求用户制作原型。

| 步 | 动作 | 阻塞 / 默认 |
| --- | --- | --- |
| 1 | **样式裁决**（§2） | 先核参考图用途和目标版本 |
| 2 | **路径 / 样板**（§3–4） | 解析客户端路径；优先读落盘 notes；有路径则导出/登记样板；无同版样板时标明缺口，见 §4.4 |
| 3 | **分辨率**（§5） | 默认 **1x**；2x 须用户明确并在 manifest 标 `scale` |
| 4 | **版本目录**（§11） | 首次 `v1`，改动递增 `vN`；禁止覆盖旧版 |
| 5 | **小组件生成**（§7–8、§10） | 用 prompt 骨架优先产出**可复用通用小组件**（边框角/边、底板、页签、按钮零件、关闭钮等），避免一张完整图烤死 |
| 6 | **组件化拼装**（§10） | 在 PSD 内用小组件拼装整窗/整钮；保留可编辑图层（小组件 / 文字 / 素材）与画布旁「素材区」 |
| 6.5 | **布局契约**（§15 / [ui-layout-qa.md](ui-layout-qa.md)） | 完整窗/面板：写 `layout:`（regions / overlays / sibling_rules）；先蒙版再摆上层；核对适用的 L1–L6 |
| 7 | **状态派生**（§9） | **先按场景推断状态清单**（§9.0：点击类激活/未激活、悬停等；对齐 MapleButton 四态 / TwoSpriteButton 二态）；再优先 PS 规则从 `normal` 派生；不像原生再单态 AI 重生成 |
| 8 | **preview 验收**（§13 + §15） | `photoshop_get_preview` + 对照清单与布局 PASS/FAIL 表；不合格迭代 |
| 9 | **导出 vN**（§10–11） | PNG **与对应 `.psd`** → `docs/features/<功能>/ui/<组件>/vN/` + `manifest.md`（含 psd 路径、组件列表） |
| 10 | **（可选）入库**（§12） | 按 §12 隔离写入、复读并验目标端，部署另核授权 |

## 2. 样式与布局

- 按用户指定用途使用参考图，区分造型、功能分组和布局。未指定外观时沿用目标版本的原生控件。仅当来源冲突且影响选择时询问。
- 按目标窗口实际使用的地区、构建与主题分别采样。经典 083、国服 223 和台服 282.5 分开记录字体、边框、控件状态、取色坐标、透明度和来源。按 [布局校验](ui-layout-qa.md) 处理跨版本布局选择。
- 扩图先标出保留区及新位置，核对原像素和接缝。交互文字尽量留给客户端渲染。母稿、无字素材与合成预览分开保存。

---

## 3. 客户端路径与会话记忆

出图前须能对照原生资源（或用户确认的参考图）。按下列顺序找线索，先核实版本、资源根和用途，旧路径不能直接当作本次写入目标。

1. **本会话已确认**的客户端 / `Data` 路径  
2. **产物 notes**：`docs/features/<功能名>/notes/client-path.md`（或同目录等价笔记）  
3. **项目约定**：`docs/features/_native-samples/` 旁的路径说明、或 `CLAUDE.md` / `AGENTS.md` / README / `docs/` 中的客户端路径  
4. **其它功能**产物 notes / 历史清单中的路径  
5. 缺路径时先用现有素材，按 §4.4 标注证据缺口。确实依赖缺失的原图或版本时再询问。

### 3.1 必须落盘（避免重复追问）

用户一旦给出客户端 / `Data` 路径：

1. 写入 **`docs/features/<功能名>/notes/client-path.md`**（本功能）；若项目尚无全局约定，可同时写入 `docs/features/_native-samples/README.md` 或项目 notes 中的「默认客户端路径」
2. 内容至少含：绝对路径、确认日期/会话、适用版本线索（如 v083）
3. **后续会话优先读上述文件**，禁止在已有落盘记录时再次空问「客户端在哪」

有路径时：用 **orange-wz** 查询 / 导出相关 UI 节点 PNG，或读取用户已导出截图；实测尺寸与色板写入样板旁或该次 `manifest.md`（可覆盖 §6 经验值）。

---

## 4. 原生样板库约定

### 4.1 目录

业务项目内（优先）：

```text
docs/features/_native-samples/
  README.md              # 客户端路径、版本、导出说明
  palette.md             # 或嵌入 README：主色/辅色/高光/阴影 RGB
  sizes.md               # 或嵌入 README：常见控件尺寸表
  manifest-template.md   # 可复制的 manifest 骨架（见 §11.1）
  inventory/             # 背包样板 PNG + 可选 notes
  equip/
  skill/
  keyconfig/
  map/                   # 小地图 / 世界地图
  quest/
  shop/
  dialog/                # NPC 对话
  menu/
  hotkey/                # 快捷栏
  statusbar/             # 状态栏 / HUD
```

skill 包本身不附带像素资源；Agent 在业务项目中维护上述目录。跨项目复用时，可把样板说明路径写进项目文档并交叉引用。

### 4.2 核心窗体清单（应对齐）

| 样板目录 | 功能 | 关注点 |
| --- | --- | --- |
| `inventory/` | 背包 / 消耗 / 其他 | 格子、页签、金币栏、关闭钮 |
| `equip/` | 装备 | 槽位框、角色纸娃娃区、背景纹理 |
| `skill/` | 技能 | 技能格、等级字、页签 |
| `keyconfig/` | 键盘设置 | 键位格、说明区 |
| `map/` | 小地图 / 世界地图 | 边框、缩放钮、标记点 |
| `quest/` | 任务 | 列表、详情羊皮纸区 |
| `shop/` | 商店 / 交易 | 列表行高、确认钮 |
| `dialog/` | NPC 对话 | 立绘位、选项钮、名字牌 |
| `menu/` | 系统菜单 / 设置 | 竖排按钮、分隔 |
| `hotkey/` | 快捷栏 | 槽位 |
| `statusbar/` | 状态栏 / HUD | HP/MP 条底板 |

绘制任一新 UI 前，至少打开**同类**样板对照；缺哪类就补采哪类。

### 4.3 首次有客户端路径时

1. 按上表用 orange-wz（或已有导出）拉取代表性 PNG → 写入对应 `_native-samples/<类>/`
2. 更新 `README.md`：路径、版本、导出日期、节点线索
3. 色板 / 尺寸表写入样板旁（`palette.md` / `sizes.md`）或 README 表格
4. 之后出图**优先对照样板**，再对照单次功能的实测采样

### 4.4 无样板时

仅目标为 083 时可参考 §6。其他版本沿用同版资料，缺样时标为待核。以下为 083 的示例。

- `样板：无同版样板，待核（083 可参考 §6）`
- `采样：未实测`（若亦无客户端路径）

---

## 5. 分辨率约定

| 规则 | 说明 |
| --- | --- |
| **默认** | **1x 原生像素**（与经典客户端 UI 位图一致） |
| **2x / 高分** | 仅当用户**明确**要求（如插件高分、Retina 资源）时使用 |
| **manifest** | 必须写 `scale: 1x` 或 `scale: 2x`（及目标逻辑尺寸） |
| **禁止** | 无说明混用 1x/2x；禁止把 2x 图当 1x 节点入库 |

---

## 6. v083 原生绘制参考（只适用于 083）

以下为经典 v083 系 UI **经验基线**；有实测 / 样板时以实测为准。

### 6.1 整体气质

- **像素游戏 UI**：1x 像素对齐；硬边；轻微斜切立体边（亮边在上/左，暗边在下/右）
- **材质**　以同类窗体为准。先找背景、边框、内容区和标题条的分界，只在样板采用木框或羊皮纸时沿用相应材质。
- **信息密度**：偏紧凑，少留大块空白；对齐格子与页签

### 6.2 同版不同窗体的取色样例

本仓 `xy_docs/个人情报/通用经验-冒险岛083原生UI绘制逻辑系统化规范.md` §11.5 收录以下原生位图采样。该文档与采样图留在源码仓。仅作对应 083 控件的查证线索，优先采用本次同窗口、同状态的素材。

| 样本 | 记录色值 | 原生位图定位 |
| --- | --- | --- |
| 任务标题条 | `#4488BB` | Quest children_3 |
| 角色粉、蓝标签 | `#D66293`、`#5E8FBA` | Stat children_0、children_1 |
| 黄绿按钮 | `#BBCC33`、`#CCDD44` | Stat children_6 |
| 装备槽、侧栏和边框 | `#BBCCDD`、`#557799`、`#7799AA` | Equip children_1、children_2 |

对比原图与截图时，先对齐采样矩形、缩放、状态和透明度。避开文字及边线，记录区域、主色和像素数。技能行的浅蓝色与整窗背景主色来自不同区域，不能据此认定渲染色偏。

### 6.3 禁止（反「一眼 AI」）

- 紫–靛大渐变、霓虹描边、玻璃拟态、大面积高斯柔光
- 过度圆角胶囊钮、Material / iOS 扁平无边框
- 矢量光滑插画风、照片级材质、过厚投影
- 随机噪点「油画滤镜」、文字糊成抗锯齿光晕（标题可用清晰描边，勿发虚）

### 6.4 排版

- 标题居中或左对齐跟原生同类窗
- 关闭钮一般在标题栏右上
- 页签在内容区顶部；选中页签与内容底衔接无缝
- 滚动条：上/中/下/滑块分件，勿做成现代细条
- **叠层几何**：上层须落在下层背景色区 / 内容安全区内；相邻对齐与边距见 **§15** 与 [ui-layout-qa.md](ui-layout-qa.md)

---

## 7. Prompt / 生成模板（083 示例）

以下前缀、材质、色板和禁项只适用于对应的 083 样板。为其他版本出图时，按同版参考替换这些描述，缺少样本先标为待核。

生成前把下列骨架填入 `photoshop_generate_image`（或等价）prompt；**必嵌**：目标尺寸、像素硬边、原生配色、禁项、状态说明。

### 7.1 083 组件前缀

```text
MapleStory classic v083-style game UI bitmap, exactly {W}x{H} px, 1x native pixels,
sharp pixel-hard edges, no anti-aliased glow, match the reference window materials,
colors: {border/bg/title RGB or “match sample”}.
FORBIDDEN: purple-indigo gradients, glassmorphism, soft gaussian glow, neon outlines,
pill capsules, Material/iOS flat, photo-real materials, thick drop shadows, painterly noise.
Opaque or transparent BG as needed for control. Output clean sprite, no mockup chrome.
```

### 7.2 窗体九宫格

```text
{公共前缀}
Nine-slice window frame for MapleStory UI: separate or labeled tiles
nw/n/ne/w/c/e/sw/s/se. Corners fixed size; edges/center tileable without seam or blur.
Title bar {H}px, border thickness ~{N}px, {sampled material} content area. Style: {native|ref}.
State: static frame (no button states). Match sample: {path or “v083 baseline”}.
```

### 7.3 四态按钮

```text
{公共前缀}
MapleStory UI button sprite, size {W}x{H}. Generate ONLY the “normal” state first:
{sampled material, bevel and light direction}. Label area empty or {text}.
Do NOT generate mouseOver/pressed/disabled in this pass — those will be derived in PS.
```

派生说明写入迭代笔记即可；若必须单态 AI 重生成，另开 prompt 并写清与 `normal` 的差分（见 §7.6、§9.2）。

### 7.4 页签

```text
{公共前缀}
MapleStory tab control, size {W}x{H}. Unselected tab first (or selected if specified).
Selected tab must flush-seam with content panel top; unselected slightly recessed/dimmer.
Pixel edges; match inventory/skill tab samples if available.
```

### 7.5 勾选 / 开关

```text
{公共前缀}
MapleStory checkbox (or toggle), size {W}x{H}. Unchecked box with native bevel first;
checked = same box + clear checkmark/dot matching classic client. Hard pixels, no gloss.
```

### 7.6 状态差分（写入 prompt 或派生步骤）

| 状态 | 相对 `normal` |
| --- | --- |
| `mouseOver` | 略提亮或描边微变，外形不变 |
| `pressed` | 压暗 **或** 高光/阴影对调（凹下），与 normal **明显可辨** |
| `disabled` | 降饱和、变灰、对比降低，轮廓仍清晰 |

---

## 8. 窗体九宫格与可拉伸件

大窗体 / 可缩放面板按客户端既有命名导出；无既有名时用：

```text
nw  n  ne
w   c  e
sw  s  se
```

- 角块固定尺寸；边与中心可平铺/拉伸且不断纹
- 生成后检查拉伸缝：禁止明显拉伸模糊或接缝色差

---

## 9. 控件多状态与状态派生流水线

**凡可点击 / 可选中 / 可悬停交互的图**必须出齐适用状态，禁止只交一张「好看的默认图」。Agent 须按 **UI 适用场景自动判断**需要哪些状态并生成，**不要等用户逐态点名**（场景歧义时再问）。

### 9.0 场景自动推断（必须）

出图前先根据控件角色与落点控件类型，确定「状态清单」，写入该次 `manifest.md` 的「状态列表」，再进入生成 / 派生。

| 场景 / 控件角色 | 最少须交付的状态 | 原生常见落点（参考） |
| --- | --- | --- |
| **点击类**（普通按钮、确认/取消、关闭、箭头等） | **未激活 / 常态** + **激活类态**（按下 / 选中，视控件而定）；交互钮通常再含 **鼠标悬浮**、**禁用** | `MapleButton` 四态：`normal` / `mouseOver` / `pressed`（或 `mouseDown`）/ `disabled` |
| **二态切换 / 页签选中**（背包页签、开关式底图、enabled↔disabled 二精灵） | **激活（选中 / enabled）** + **未激活（未选 / disabled）**；若该场景原生另有悬停则一并出 | `TwoSpriteButton` 等双图控件：两张图分别对应两态 |
| **同一小组件多交互反馈** | 除激活/未激活外，按场景补 **鼠标悬浮（mouseOver）** / **未悬浮（normal）**，以及 `pressed`、`disabled` 等适用态 | 与现有 WZ 节点树对齐；无现成树时按上表默认 |

推断原则：

1. **看交互，不定死文件名**：用户说「画个按钮 / 页签 / 勾选」时，默认按上表出齐；勿只出一张静态图。
2. **对齐原生控件契约**：已知落点是 `MapleButton` → 按四态；是 `TwoSpriteButton` / 页签二态 → 按激活+未激活（两图）；有客户端样板则对照样板节点名。
3. **同组件可多套状态图**：一个视觉小组件可同时需要「选中与否」与「悬停与否」等多套差分；能派生则派生（§9.2），不能则单态补画。
4. **仅静态装饰**（纯边框、九宫格底板、不可点图标底）→ 可标 `State: static`，免交互态；在 manifest 写明「静态件」。
5. **歧义才问用户**：例如既可做成四态钮又可做成二态页签、或目标节点树未知时，列出候选状态方案请用户抉择；否则自行推断并生成。

### 9.1 类型 → 最少状态（速查）

| 类型 | 最少状态 | 命名建议（对齐常见 WZ） |
| --- | --- | --- |
| 按钮（`MapleButton` 系） | `normal` / `mouseOver` / `pressed`（或 `mouseDown`）/ `disabled` | `BtXxx/normal` 等 |
| 页签 / 二态钮（`TwoSpriteButton` 系） | 未选/未激活 + `selected`/激活（及悬停若原生有） | 与现有 Tab / 双精灵节点一致 |
| 勾选 | 未选 + `checked`（及禁用若需要） | |
| 开关 / 箭头 | 同按钮四态 | |

中文语义对照（写入说明或与用户沟通时可用）：

| 中文 | 常见英文 / 节点名 | 含义 |
| --- | --- | --- |
| 未激活 / 未选 / 常态 | `normal`、未选页签、`disabled`（二态里的关闭侧） | 默认可见、未按下/未选中 |
| 激活 / 选中 / 按下 | `selected`、`pressed` / `mouseDown`、二态 `enabled` | 当前选中或按下反馈 |
| 鼠标悬浮 | `mouseOver` | 指针悬停、未按下 |
| 未悬浮 | 通常即 `normal` | 无悬停时的底图 |
| 禁用 | `disabled` | 不可点；四态钮必备 |

### 9.2 优先派生（不要四态各自全生成）

```text
1. AI / 绘制 → 仅产出高质量 normal（及静态件、九宫格）
2. Photoshop 规则派生其它态：
   - pressed  ：压暗，或高光↔阴影对调（模拟按下）
   - mouseOver：小幅提亮 / Curves 微抬
   - disabled ：去饱和 + 降对比
3. photoshop_get_preview 对照原生/样板
4. 仅当某态「不像原生」→ 对该单态单独 AI 重生成（带 §7.6 差分）
5. 导出各态 PNG **与同版 `.psd`** 到 vN（§10–11）
```

### 9.3 推荐 Photoshop MCP 步骤顺序

1. `photoshop_ping`（本会话首次）
2. 需要时 `photoshop_get_capabilities`
3. 有参考/样板：`photoshop_open_image` 打开对照
4. `photoshop_get_state`；多文档时钉 `document_id`
5. `photoshop_generate_image`（或绘制）→ **优先小组件 / normal 零件**（§10），非必要不生成整窗烤死图
6. 在 PSD 内**组件化拼装**；保留小组件图层组、文字层、素材区（§10）
7. `photoshop_get_preview` 验收 normal / 拼装效果
8. 派生其它态：优先 recipe / 调整层（亮度对比、曲线、色相饱和度）；细修可用原子工具；**整组包在可撤销步骤内**
9. 每态 `photoshop_get_preview`；不合格 → 单态重生成或再调（优先改小组件/文字层，非必要不对整图重新 AI 生成）
10. 导出 PNG + **保存 `.psd`** → 整理到 `ui/<组件>/vN/`

禁止默认对四态各跑一遍完整 AI 生成（费时且难对齐外形）。

---

## 10. 组件化拼装与 PSD 分层保留

完整 UI（整窗、整钮、整面板等）须走 **组件化 → 拼装 → 导出**；与 §9 状态派生、§4 样板库、§11 版本目录配合，互不替代。

### 10.1 组件化拼装

- 整窗、整钮等「完整图」**优先**用通用小组件组合：边框角 / 边、底板、页签、按钮四态零件、关闭钮、滚动条（按需）、分隔线等。
- **避免**一张图烤死（整窗/整钮一次 AI 生成成不可拆平面）；便于后期只改局部、跨功能复用零件。
- 小组件命名与图层组应对齐用途（如 `frame/nw`、`BtClose/normal`、`tab/selected`），便于 manifest「组件列表」登记。

### 10.2 PSD 分层保留

除最终合成预览效果外，交付 PSD **须保留可编辑图层结构**，不得只留一张合并终稿：

| 须保留 | 说明 |
| --- | --- |
| 各小组件图层（或图层组） | 拼入终稿的零件仍可单独显隐 / 替换 |
| 文字层 | 标题、按钮字等保持可编辑文字，禁止栅格化后无源 |
| 参考 / 贴图素材 | 采样图、参考条、未用零件可保留 |

建议画布布局：**终稿区**与旁侧 **素材区**分离——素材区摆放未拼入的零件与参考图，终稿区仅放组装结果。

### 10.3 导出与源文件

- PNG 仍按 `vN` 版本目录交付（§11）。
- **同版本目录须保留对应 `.psd`**（或在 manifest 写明明确源文件绝对/相对路径）；**禁止**只交扁平面、源文件丢失。
- 入库客户端仍只用导出的 PNG 节点（§12）；`.psd` 为可改版源，不进 WZ。

### 10.4 改版原则

- 细节调整：**优先**改小组件或文字层 → 再重导出 PNG，递增 `vN`。
- **非必要**不对整图重新 AI 生成；确需重生成时，仍应拆回小组件并保留分层 PSD。

---

## 11. 版本目录与 manifest（完整分层交付）

业务项目内路径：

```text
docs/features/<功能名>/ui/<组件名>/v1/
docs/features/<功能名>/ui/<组件名>/v2/
...
```

规则：

- **首次**输出落在 **`v1`**；同组件每次改动 → 连续递增，不跳号、不覆盖旧版
- 每版至少含：各状态 / 九宫格 PNG + **对应 `.psd`（或 manifest 标明源路径）** + **`manifest.md`**
- 用户另指定产物根时，仍保持 `ui/<组件>/vN/` 相对结构

### 11.1 manifest 必填字段

```markdown
# UI manifest — <组件名> / vN

- 样式来源：原生 | 跟图
- scale：1x | 2x
- 目标尺寸：WxH（逻辑像素；2x 时注明资源像素）
- 状态列表：normal, mouseOver, pressed, disabled, …
- 样板：_native-samples/<类>/… | 无同版样板，待核（083 可参考 §6）
- 采样路径 / 客户端：… | 未实测
- 目标节点路径：UIWindow.img/.../BtXxx/（已知时 **必填**；未知写「待定」）
- 文件→节点映射：见下表
- psd：./<组件名>.psd | 或绝对/相对源路径（禁止缺省）
- 组件列表：
  - frame/nw, frame/n, …（边框角/边）
  - panel/bg（底板）
  - tab/normal, tab/selected（页签）
  - BtXxx/normal|mouseOver|pressed|disabled（按钮四态）
  - BtClose/…（关闭钮，若有）
  - …（滚动条、分隔线等按实际列出）
- 生成说明：小组件生成 → 拼装 → normal 派生 / 单态重生成记录
- layout:（完整窗/面板**必填**；见 §15 / [ui-layout-qa.md](ui-layout-qa.md)）
  - content_regions / overlays / sibling_rules / grid / tol_px
- 布局验收：Layout QA PASS/FAIL 表路径或内嵌摘要
- 验收：§13 + §15 清单已过 / 未过项
```

**目标节点路径**：已知时必须写入，便于 §12 入库；未知则标「待定」并在功能 README 跟踪。  
**psd / 组件列表**：完整 UI 必填；极简单图标且确无分层必要时，在生成说明写清例外原因。  
**layout**：完整窗体 / 面板 / 对话框必填；极简单独图标可写「无叠层，免 layout」。

---

## 12. 入库半自动 recipe（orange-wz）

生成验收通过后，若需进入客户端资源：

### 12.1 文件名 / 状态 → WZ 节点映射

| 产物文件（约定） | 典型 WZ 节点 |
| --- | --- |
| `normal.png` | `.../BtXxx/normal` 或 `.../normal/0`（以现有树为准） |
| `mouseOver.png` | `.../mouseOver` |
| `pressed.png` 或 `mouseDown.png` | `.../pressed` 或 `.../mouseDown` |
| `disabled.png` | `.../disabled` |
| `nw.png` … `se.png` | 与现有九宫格子节点同名 |
| `*.psd` | **不入库**；仅版本归档源文件 |
| `vN/` 目录名 | **不是** WZ 节点名；仅版本归档。入库用 manifest 内「目标节点路径」 |

以客户端已有 UI 树为准；冲突时记入 manifest「映射差异」。

### 12.2 推荐步骤（交叉 [toolchain.md](toolchain.md) orange-wz）

```text
1. 确认目标 .img 与节点路径（manifest）
2. orange-wz：load 资源（勿在客户端占用时强写 live）
3. 按映射写入/替换画布节点（PNG → 节点）
4. save_as 到独立输出。跨版本按目标仓规显式转换，释放本轮会话
5. 按目标规格复读、抽样 verify，用隔离客户端自检、短启并验证对应入口
6. 明确部署时再核实目标、备份、占用和回滚，按仓规原子替换并复核
```

- **禁止**对 live `.img` 裸拷覆盖  
- 遇到占用保留现场。无授权不得结束用户进程或覆盖文件。
- 细节与端口：见 toolchain orange-wz 节

---

## 13. 出图验收清单

按本轮交付内容逐项验收。仅检查布局或出预览时跳过分层稿、完整版本目录及入库等不适用项。证据缺失标未验。

### 13.1 对照 manifest

- [ ] `scale` 已标且未混用 1x/2x
- [ ] 目标尺寸与导出 PNG 一致（像素）
- [ ] 状态齐全：已按 §9.0 场景推断；可点/可选控件含激活与未激活；交互件含 mouseOver 等适用态（MapleButton 四态 / TwoSpriteButton 二态等）
- [ ] `目标节点路径` 已填或明确「待定」
- [ ] 样板 / 采样来源已写（写明目标版本，缺同版样板标待核）
- [ ] `psd` 路径已填；同版目录有对应 `.psd`（或源路径可打开）
- [ ] `组件列表` 已列（完整 UI）；拼装所用小组件与图层组可对应

### 13.2 禁区关键词 / 观感自检

对照 preview 与（若有）样板并排：

- [ ] 无紫–靛大渐变、玻璃拟态、大柔光、霓虹、胶囊 Material 风
- [ ] 硬边像素感；按下态可辨；禁用态可辨
- [ ] 九宫格（若有）接缝无模糊色差
- [ ] 与原生/样板并排不「一眼 AI 海报」

### 13.3 组件化与 PSD

- [ ] 完整图由可复用小组件拼装，非一张烤死平面（有合理例外则已写明）
- [ ] PSD 保留小组件图层/组、文字层、参考/贴图素材；建议终稿区与素材区分离
- [ ] 改版走「改零件/文字 → 重导出」，非必要未对整图重新 AI 生成

### 13.4 流程与产物

- [ ] 目标版本和参考图用途明确，同版控件及交互状态分别对照
- [ ] 客户端路径已解析或已标注未实测；用户给过的路径已落盘 notes
- [ ] 已写入 `docs/features/<功能名>/ui/<组件>/vN/`（PNG + `.psd` + `manifest.md`）
- [ ] 需入库：已走 §12 orange-wz 并抽样验证（仅 PNG 节点）

### 13.5 布局 / 叠层几何（完整窗必过）

细则：[ui-layout-qa.md](ui-layout-qa.md)；轻量 skill：`maplestory-ui-layout-qa`。

- [ ] `manifest` 已含 `layout:`（regions / overlays / sibling_rules），或已注明「无叠层，免 layout」
- [ ] 拼装时曾用 region 蒙版（或等价标尺）约束上层位置
- [ ] L1 色区归属、L2 安全区/裁切、L3 边距网格、L4 兄弟对齐、L5 原生习惯、L6 动态空态逐项记录，缺证据标未验
- [ ] 无 FAIL 项残留；建议修正已落实并复检

---

## 14. Photoshop MCP 完整分层交付流程

**接入路径与配置模板（必读）**：[toolchain.md §7](toolchain.md#7-photoshop-mcp)。

**推荐**：出图前先读本文件 **§1 剧本、§7 模板、§9 多状态（含 §9.0 场景推断）、§10 组件化/PSD、§15 布局**，再调 MCP。

- Cursor 配置键名多为 `photoshop`；工具侧常为 **`user-photoshop`**
- 传输 **stdio**；**调用前先读** schema（`mcps/user-photoshop/tools/`）
- 会话首次：`photoshop_ping` → 改文档前 `photoshop_get_state` → 生成后 `photoshop_get_preview`
- 允许 AI 生成 **小组件 / normal**；完整图优先拼装（§10）；其它态优先派生（§9）
- 默认 MCP 导出目录仅作中转 → 必须整理进 `ui/.../vN/`（含 `.psd`）
- 最终交付以版本目录（PNG + psd）+ `manifest.md` + §13 / §15 清单为准

---

## 15. 布局契约与叠层审美（摘要）

完整规则、提示词与 PASS/FAIL 表格式见 **[ui-layout-qa.md](ui-layout-qa.md)**。独立触发 skill：`maplestory-ui-layout-qa`。

### 15.1 核心原则

1. **下层定区、上层入区**：背景素材的标题条 / 羊皮纸 / 灰底等色块 = `content_regions`；按钮、标题、列表只能落在对应区内。  
2. **clip 区不溢出**：上传区、列表、功能内容 `clip: true` 时不得画出 padding 内缩矩形。  
3. **网格边距**：优先用本版实测值，无样板的 1x 初稿可用 4/8px 和 1px 容差。
4. **兄弟对齐显式化**：底对齐 / 左对齐 / 居中等写入 `sibling_rules`，禁止同排混用。  
5. **验收可审计**：必须输出 Layout QA PASS/FAIL 表，禁止「看起来还行」。

### 15.2 拼装口令（缩略）

```text
先贴 bg → 半透明 region 蒙版 → 再放 overlays；
控件中心落在 fill_hint 色带内；clip 不溢出；sibling 按契约对齐并核对实测 gap。
```

### 15.3 与绘制剧本的衔接

- 步 6 拼装时同步建 `layout:` 与蒙版层  
- 步 8 preview 时跑 §13.5 / ui-layout-qa §4  
- 极简单独图标可免 layout，须在 manifest 注明  

---

## 延伸阅读

- [SKILL.md](SKILL.md) — 主规范门禁与闭环
- [ui-layout-qa.md](ui-layout-qa.md) — 布局契约 / 色区安全区 / 对齐校验全文
- `maplestory-ui-layout-qa` — 布局校验独立 skill
- [toolchain.md](toolchain.md) — Photoshop / orange-wz 接入
- [checklist.md](checklist.md) — 交付检查清单
