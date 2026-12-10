---
name: maplestory-ui-layout-qa
description: >-
  冒险岛（MapleStory）客户端 UI / 素材分层布局审美与对齐校验：下层背景色区与安全区、
  上层控件归属、边距网格、相邻对齐（底/左/居中）、Layout Contract 与 PASS/FAIL 验收表。
  Use when the user mentions 布局、对齐、居中、边距、安全区、色区内、排版校验、叠层位置、
  标题条、内容区、素材位置、layout QA、ui layout，或反馈 UI 偏了/压边/跑出底板/按钮不齐；
  also when compositing MapleStory window frames, panels, buttons over background sprites；
  以及 页签、tab、分类、激活态、未激活、激活粉、未激活灰、enabled/disabled、背包分类、
  文字图标名称定位、元素位置、控件状态色、TwoSpriteButton 状态问题。
---

# maplestory-ui-layout-qa（冒险岛 UI 布局审美校验）

轻量入口：只做**叠层几何与排版校验**。完整出图/多状态/入库仍走主 skill `xiaoye-MapleStory-dev` + `ui-photoshop.md`。

> 细则全文：同目录 [`ui-layout-qa.md`](ui-layout-qa.md)（安装脚本会 sidecar 复制）；仓库内亦见主包 `ui-layout-qa.md`。

---

## 何时启用

- 背景上摆按钮 / 标题 / 列表 / 上传区 / 功能内容  
- 「保证在白色/灰色标题区内」「只能显示在这块底板里」  
- 相邻 UI 底对齐 / 左对齐 / 水平或垂直居中  
- 交付前布局自检；用户说偏了、压边、跑出区域、两个钮不齐  
- 文字 / 图标 / 名称 / 按钮 / 内容的定位（偏了、压边、跑出底板）  
- 页签 / 分类 tab 的背景与状态色（激活粉、未激活灰、enabled/disabled、背包分类切换）  

---

## 默认采纳方案（命中上述问题直接用，不必重新调研）

### 元素定位
自绘位图无 DOM，坐标由**背景 PNG 烘焙的色块**决定，非写死常数。导背景 PNG 量色块 → 按语义对齐：名称/标题=色块双中心（按 ink_top 修正）；数值/文本=左对齐+垂直中心；图标=图标框中心；按钮=按钮条中心；烘焙标签的值只画右侧空栏。浮层紧贴主窗边缘。每处写"色块+对齐"依据。走下方 Layout Contract + 六维 PASS/FAIL。

### Tab / 分类状态色
**状态色烘焙在 `Tab/enabled` / `Tab/disabled`（或 selected/normal）贴图帧里，由状态按钮（TwoSpriteButton 等）按态切帧，引擎不自绘底板。**"激活粉/未激活灰"是贴图两态本身——按态选对帧贴上即可，**禁止额外画背景板**。
- 先分清粉/灰是**文字色**（透明底+纯色字）还是**贴图自带底色**：导两帧比 PNG 数据 + alpha，禁截图目测。
- 先出 normal 再 PS 派生 selected（提亮/换色/与内容底无缝）；置灰按原生判据选 disabled 帧，端上只做视觉提示。
- 反模式：跨控件类比"有底板"、硬塞通用九宫格蓝灰底板导致叠字、参考端截图当实现依据、只改一处等截图。

> 去本地化的完整方案与验收细则见：`xy_docs/个人情报/通用经验-UI定位与Tab状态色-可实施方案.md`（跨项目通用，无具体路径/版本/SHA/端别）。

---

## 必做剧本（短）

1. **写 Layout Contract**（`manifest.md` 的 `layout:`）：`content_regions` + `overlays` + `sibling_rules`  
2. **有原生资源**：用 orange-wz（origin/矩形）校正 region，禁止纯猜  
3. **拼装**：先 bg → 半透明 region 蒙版 → 再 overlays  
4. **preview**（Photoshop MCP `photoshop_get_preview` 或合成 PNG）  
5. **按维度出 PASS/FAIL 表**；FAIL 给 `dx/dy` 或 gap 修正 → 迭代到全 PASS  

---

## Layout Contract 最小模板

```yaml
layout:
  scale: 1x
  bg: { id: back, size: [W, H] }
  content_regions:
    - { name: title_bar, rect: [x, y, w, h], fill_hint: title_blue, default_align: center }
    - { name: body, rect: [x, y, w, h], fill_hint: parchment, padding: [8, 8, 8, 8] }
  overlays:
    - { id: title_text, region: title_bar, align: center }
    - { id: BtClose, region: title_bar, anchor: right-center, inset: [0, 4, 4, 0] }
    - { id: content, region: body, clip: true }
  sibling_rules:
    - { group: [BtOK, BtCancel], align: bottom, gap: 4 }
  grid: 4
  tol_px: 1
```

---

## 校验维度

| ID | 检查 | PASS |
| --- | --- | --- |
| L1 色区归属 | overlay 中心在所属 region 的 fill 色带内 | 不压边框/装饰 |
| L2 安全区 | `clip:true` 不超出 padding 内缩矩形 | 无溢出 |
| L3 边距 | 空隙 ≥ padding；间距落在 4/8 网格 | 无 magic number 乱距 |
| L4 兄弟对齐 | 同组 align + gap；误差 ≤ 1px（1x） | 一致 |
| L5 原生习惯 | 对照 `_native-samples` 同类窗 | 不违和 |

---

## 校验提示词（直接用）

```text
你在做 MapleStory 客户端像素 UI 布局校验（默认 1x）。
输入：下层背景 PNG + 上层控件清单 + Layout Contract。
规则：overlay 中心须在所属 region / fill_hint 色带内；clip:true 不得溢出；
sibling 同组对齐且 gap 为 4/8；误差 ≤1px 否则 FAIL 并给 dx/dy。
输出 PASS/FAIL 表，禁止只说「看起来还行」。有样板先比样板。
```

拼装提示词：

```text
Bottom = bg sprite. Draw translucent content_regions masks, then place overlays only inside.
Centers in fill bands; clip inside padded region; sibling align + 4/8 gap grid. Use contract rects.
```

---

## 输出格式（必须）

```markdown
# Layout QA — <组件> / vN
- 结果：PASS | FAIL
| ID | 控件/规则 | 期望 | 实测 | 判定 | 建议 |
| --- | --- | --- | --- | --- | --- |
| L1 | … | … | … | PASS/FAIL | dx=… |
```

---

## 反模式

- 无 contract 凭感觉挪  
- 标题/按钮压木框或半截出标题条  
- 内容画出羊皮纸区  
- 同排对齐方式混用、gap 不统一  
- 无 PASS/FAIL 表就报「已自检」

---

## 延伸

- 主规范：`xiaoye-MapleStory-dev`  
- 出图：`ui-photoshop.md`  
- 全文：`ui-layout-qa.md`
