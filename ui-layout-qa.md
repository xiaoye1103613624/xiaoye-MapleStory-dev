# 冒险岛 UI / 素材布局契约与审美校验

> 主技能 `xiaoye-maplestory-dev` 与独立技能 `maplestory-ui-layout-qa` 共用本规范。完整绘制另读主技能目录的 `ui-photoshop.md`。

**先确定业务工程、资源地区与构建、平台、主题、语言和实际比例。** 同系列小版本可从同一目录索引开始查。逐窗核定义、实际画布、原点与状态。按同一控件记录取色坐标、RGBA、原图或合成图、尺寸、间距、裁切与点击范围。区分未选和禁用，同尺寸也要检查透明度和子页差异。

本机双仓 G1793 起的高版 UI 对接优先核国服 223 原件与布局，按窗口核台服 282.5 后备和依赖。只有目标为经典 083 外观且借用 282 功能重排时，才同尺度比较参考 282 分组与改良 083 排列，两案均用 083 样式，定稿前保留默认。样本可查技能源码仓 `xy_docs/开发复盘/版本配色与布局.md`。

---

## 0. 要解决什么

冒险岛客户端 UI 是**分层位图叠层**：下层背景（窗体底板 / 标题条 / 内容羊皮纸区）决定「可放内容」的色块与几何；上层按钮、标题字、列表、上传区等必须：

1. **落在正确色区 / 安全区内**（例如标题落在蓝/灰标题条内，正文落在米黄内容区内）  
2. **不溢出**背景设计好的内容区域  
3. **边距合理**（相对 region 的 L/T/R/B，默认贴 4/8 像素网格）  
4. **相邻控件对齐一致**（底对齐 / 左对齐 / 垂直居中 / 水平居中等）

禁止只凭「看起来差不多」交付；必须有 **Layout Contract** + **PASS/FAIL 表**。

---

## 1. 何时必须执行

触发任一即走本规范（可与 ui-photoshop §13 同轮）：

- 拼装完整窗体 / 面板 / 对话框  
- 在已有背景素材上叠加按钮、标题、列表、功能区、上传区  
- 用户提到：对齐、居中、边距、安全区、色区内、排版、布局校验、叠层位置  
- 真机/截图反馈「偏了」「压到边框」「跑出底板」「两个按钮不齐」  
- 入库前最终验收

---

## 2. Layout Contract（出图/拼装前必写）

仅需方案或诊断时在回复中列出依据与待测项。实际拼装时写入 `manifest.md` 的 `layout:` 段（YAML 或等价表格均可）。有原生对照时：**优先 orange-wz origin / 控件矩形 + REA/IDA 布局逻辑反推**，禁止纯猜。

```yaml
layout:
  scale: 1x
  bg:
    id: panel_back
    node: UIWindow.img/.../back   # 已知时填
    size: [W, H]                  # 背景逻辑像素
  content_regions:
    - name: title_bar
      rect: [x, y, w, h]          # 相对 bg 左上，像素
      fill_hint: title_blue       # 色/材质提示：title_blue | parchment | gray | wood | custom
      default_align: center       # 标题默认
    - name: body
      rect: [x, y, w, h]
      fill_hint: parchment
      padding: [8, 8, 8, 8]       # L T R B；未写则用 §3 默认
  overlays:
    - id: title_text
      region: title_bar
      align: center               # 相对 region
      inset: [0, 0, 0, 0]
    - id: BtClose
      region: title_bar
      anchor: right-center
      inset: [0, 4, 4, 0]         # L T R B 内缩
    - id: content_list
      region: body
      clip: true                  # 禁止画出 region（含 padding 内边）
      align: top-left
  sibling_rules:
    - group: [BtOK, BtCancel]
      align: bottom               # bottom | top | left | right | center-x | center-y
      gap: 4
    - group: [icon, label]
      align: center-y
      gap: 2
  grid: 4                         # 间距吸附网格；1x 默认 4
  tol_px: 1                       # 对齐误差容忍（1x）；超差 = FAIL
```

### 2.1 字段语义

| 字段 | 含义 |
| --- | --- |
| `content_regions` | 下层背景上「允许放内容」的几何区；通常对应可见色块（标题条、羊皮纸心、灰底栏） |
| `fill_hint` | 帮助视觉校验：上层控件中心应落在该 hint 对应色带内，不压装饰边/木纹框 |
| `overlays` | 上层控件相对某个 region 的锚点与内缩 |
| `clip: true` | 该控件（或列表/上传区）几何不得超出 region 的 **padding 内缩后**矩形 |
| `sibling_rules` | 同组相邻件的对齐方式与统一间距 |
| `grid` / `tol_px` | 间距吸附与对齐容差 |

### 2.2 常见原生习惯（无样板时的默认）

| 元素 | 默认 region / 对齐 |
| --- | --- |
| 窗体标题字 | `title_bar` + `center`（或左对齐跟同类样板） |
| 关闭钮 | `title_bar` + `right-center`，距右/上约 4px |
| 页签 | 贴 `body` 顶边；选中页与内容底无缝 |
| 主内容 / 列表 / 上传区 | `body` + `clip: true` |
| 底栏确认/取消 | 同组 `bottom` 对齐，`gap: 4` 或 `8` |

---

### 2.3 点击偏移与状态误判

- 将背景、控件可见墨迹和命中范围分别标注，坐标统一到客户区。先按源码核对原点、缩放、窗口偏移、分页和滚动，再对比四边内外的实际输入。命中区可以大于可见图形，但不能误触邻项。
- 对照目标主题的原帧及 alpha，核实选中、悬停、禁用由文字、底图还是代码绘制。不要直接将 083 的粉灰页签或状态命名套到其他控件。
- 记录普通、悬停、按下、禁用、取消、关闭等适用状态。动态内容核对有数据与空数据。切主题、翻页、窄窗、长文案和跨 DPI 后复查。预览只证明该图的几何结果，实际交互另列证据。

## 3. 默认边距与网格

原版实测值和已选定的布局优先。以下仅用于缺少样板的初稿。

| 项 | 1x 默认 |
| --- | --- |
| 间距网格 | **4px**（大间隔可用 8） |
| region 内边距 `padding` 未写时 | `[4, 4, 4, 4]`；内容密集窗可 `[8, 8, 8, 8]` |
| 对齐误差 `tol_px` | **≤ 1px** |
| 例外 | 有原生或契约依据时记录实测间距，保留非网格值 |

2x 时：几何数值按 scale 加倍；`tol_px` 可放宽到 2。

---

## 4. 校验维度（必过）

| ID | 维度 | PASS 条件 |
| --- | --- | --- |
| L1 | **色区归属** | 每个 overlay 的几何中心落在所属 region 内，且 visually 落在 `fill_hint` 色带内（不压边框/装饰纹） |
| L2 | **安全区 / 裁切** | `clip: true` 的控件完全落在 region 的 padding 内缩矩形内 |
| L3 | **边距** | 相对 region 边缘的空隙 ≥ 约定 padding；间距满足实测或约定的 `gap`，未指定时参考 `grid` |
| L4 | **兄弟对齐** | `sibling_rules` 同组对齐误差 ≤ `tol_px`；`gap` 一致 |
| L5 | **原生一致性** | 与 `_native-samples/` 同类窗（关闭钮、标题、页签习惯）并排不违和 |
| L6 | **空态可见**（若含动态内容） | 无数据时仍有占位，不整片空白冒充「没做」；与主 skill「子窗排查」一致 |

有 FAIL 时给出 `dx/dy` 或 padding、gap 修正并复核。证据缺失标未验，无动态内容等不适用项写明原因，不能算作实测通过。

---

## 5. 完整拼装流程

```
1. 读/建 Layout Contract → 写入 manifest.md
2. 有客户端路径：orange-wz 查 bg / 控件 origin，校正 rect（可记 evidence）
3. 合成预览或在 PS 中贴 bg → 建半透明 region 蒙版层（命名 region/*）→ 再放 overlays
4. photoshop_get_preview（或导出合成 PNG）
5. 按 §4 出 PASS/FAIL 表（禁止只说「看起来还行」）
6. FAIL 项修正 → 再 preview → 适用项通过后继续出图验收。入库另核授权和目标
```

可选：真机或原端截图用 OmniParser 框控件，与 contract 的 region 对比（截图仍是备选，坐标优先 IMG）。

---

## 6. 提示词骨架

### 6.1 拼装阶段（嵌进出图/摆放）

```text
MapleStory 1x pixel UI compositing. Bottom layer = background sprite.
Draw translucent content_regions masks first, then place overlays ONLY inside their region.
Rules: overlay center must sit in fill_hint color band; clip:true must not overflow padded region;
sibling groups share one align mode; use measured or agreed gaps. No guessing — use Layout Contract rects.
```

### 6.2 校验阶段（验收专用）

```text
你在做 MapleStory 客户端像素 UI 布局校验（默认 1x）。
输入：下层背景 PNG + 上层控件清单 + Layout Contract（regions / overlays / sibling_rules）。
规则：
1) 每个 overlay 几何中心必须落在所属 region 内，且不压 region 外的边框/装饰。
2) clip:true 内容不得超出 region 的 padding 内缩矩形。
3) sibling_rules：同组对齐一致，gap 按本版实测或约定。
4) 对齐误差：按约定 tol_px；超差标 FAIL 并给出建议 dx/dy。
5) 输出：PASS/FAIL 表（控件、期望、实测、建议修正）。禁止只说「看起来还行」。
对照：有原生样板则先比样板，再比通识审美。
```

### 6.3 失败修正话术

```text
按 FAIL 表逐项改 PSD 图层位置（优先改坐标，不重烤整图）。
改完重新 preview，只复检失败项与受影响 sibling 组，直至适用项通过或明确标注未验原因。
```

---

## 7. 验收输出格式（必须）

仅需判断时直接回复。交付完整窗时写入 `manifest.md` 或 `notes/layout-qa-<组件>-vN.md`。点击与拖放另列交互结果，记录原始和缩放后的命中实测或未验，不能用 L1–L6 代替。

```markdown
# Layout QA — <组件> / vN

- Contract：见 manifest layout:
- Preview：<路径或 PS 文档名>
- 结果：PASS | FAIL | 未验 | 不适用

| ID | 控件/规则 | 期望 | 实测 | 判定 | 建议 |
| --- | --- | --- | --- | --- | --- |
| L1 | title_text | center in title_bar | ok / 偏左 3px | PASS/FAIL | dx=+3 |
| L4 | BtOK,BtCancel | bottom, gap=4 | gap=6 | FAIL | dx 调整使 gap=4 |
```

---

## 8. 与其它规范的关系

| 文档 | 关系 |
| --- | --- |
| 主技能 `ui-photoshop.md` | 出图/多状态/组件化；本文件补「叠层几何」；§13 须含本文件 §4 |
| 主技能 `SKILL.md` 子窗排查 | 渲染原点不一致、值未对齐烘焙标签 → 用本文件 contract + 量像素 |
| orange-wz / REA / IDA | rect / origin 的权威来源 |
| OmniParser | 仅主路径不足时的视觉框备选 |

---

## 9. 反模式（禁止）

- 无 contract 直接「凭感觉挪控件」  
- 标题压在木框/装饰上，或按钮半截出标题条  
- 列表/上传区画出羊皮纸内容区  
- 同排按钮一个底对齐一个中对齐、gap 忽大忽小  
- 验收只写「已自检」无 PASS/FAIL 表  
- 把「代码里有 draw」当成「布局已正确」
