# UI 组件绘制 · v1 manifest · 美容室物品格

- 日期：2026-12-11
- 参照：`_xy_test_temp/参考图_美容室.png`（589×491，从 DSH 附件物理文件取色）
- 样式：跟参考图（用户指定"参照图1"）
- 分辨率：1x（原生像素）
- 取色方式：PIL 对原图逐区域采样真实 RGB（非目测），见 `_xy_test_temp/sample3.py`、`sample4.py`

## 实测色板（真实 RGB / HEX）

| 组件 | HEX | RGB | 采样来源 |
| --- | --- | --- | --- |
| 标题栏底 | #FFFEFF | 255,254,255 | y=8 横扫白系 |
| 标题栏深蓝描边 | #7692A8 | 118,146,168 | 顶边 y=0 |
| 卡片米白 | #E4DFD7 | 228,223,215 | 卡片区主色 |
| 卡片亮边/暗边 | #FFFFFB / #AAA9A3 | — | 斜切立体边 |
| 格间隙白 | #FFFFFF | 255,255,255 | x=113 竖带 |
| 激活页签粉 | #F9BBC9 / #DC5F80 | — | 造型页签 |
| 未激活页签灰 | #AFADAB / #ECF0F0 | — | 发型/染发页签 |
| 黄绿按钮(应用) | #A4B543 / #C3D55F | — | y=170-184 色带 |
| 粉按钮(删除) | #DFA2C5 / #FFC4EF | — | y=170-184 色带 |
| 蓝按钮(保存) | #4F96C7 / #ADD1ED | — | 标题栏同族 |
| 名称条深蓝黑 | #2C313A | 44,49,58 | y=149-158 |
| 阴影深褐 | #1A1305 | 26,19,5 | 角色脚下 y=270 |

## 组件清单（16 个，可复用零件）

`components/v1/`：
- 静态件：title_bar / bt_close / tab_active / tab_normal / item_card / shadow / nameplate
- 按钮三态：bt_apply / bt_delete / bt_save 各 `normal` + `pressed`(×0.75) + `mouseover`(×1.12)

## 状态列表（§9.0 场景推断）

- 页签（TwoSpriteButton 二态）：`tab_active` / `tab_normal`
- 按钮（点击类）：normal + pressed + mouseover（disabled 未出，静态演示无需）

## Layout Contract（叠层几何）

```yaml
layout:
  scale: 1x
  canvas: {size: [460, 240]}
  bg: {id: white, size: [460,240]}
  overlays:
    - {id: title_bar, pos: [0,0]}
    - {id: bt_close, pos: [440,2]}
    - {id: tab_active, pos: [4,22]}
    - {id: tab_normal_1, pos: [42,22]}
    - {id: tab_normal_2, pos: [80,22]}
    - {group: card_0, base: [4,45]}
    - {group: card_1, base: [230,45]}
    # 每卡内: shadow +33/+130, nameplate +3/+148, apply +3/+163, delete +56/+163
  grid: 4
  tol_px: 1
```

## 交付物

- 分层源：`assembly_layers.psd`（15 可编辑图层，Photoshop 实测可打开 460×240）
- 合并预览：`assembly_preview.png`
- 图层名（ASCII，psd-tools/mac_roman 编码限制）：title_bar, bt_close, tab_zaoxing_active,
  tab_faxing_normal, tab_ranfa_normal, card_0, shadow_0, nameplate_0, bt_apply_0,
  bt_delete_0, card_1, shadow_1, nameplate_1, bt_apply_1, bt_delete_1

## 绘制方法说明（诚实声明）

- 用户要求"尝试用 PS MCP 绘制"：当前 DSH 会话未暴露 `photoshop_*` MCP 工具（工具列表仅 dbx），
  但本机 Photoshop 25.12.4 已安装且在跑；通过 win32com 确认 COM 可用（COM_OK）。
- 组件逐像素绘制：PIL（确定性、可复核），等价 photoshop_generate_image 的"小组件 normal 零件"步。
- 分层 PSD：psd-tools 构建 15 图层（因 COM 逐图层粘贴定位晚绑定易错，改用更稳的 psd-tools）。
- Photoshop 验证：`app.Open(psd)` 实测成功（PS_OPEN_OK 460×240），确认 PSD 兼容。
- 未做：把图片写回客户端 WZ/IMG（本次只验证组件绘制正确性，未入库）。

## 对 083 规范的验证结论（边画边总结）

见 `xy_docs/个人情报/通用经验-冒险岛083原生UI绘制逻辑系统化规范.md` 的 v2 修订记录：
1. **标题栏底色**：规范原写"灰蓝金属渐变"→ 实测该窗为**近白 #FFFEFF + 深蓝描边**，说明标题栏底色随窗体而异，规范已改为"以实测为准"。
2. **阴影素材**：规范原未覆盖 → 新增"摆放位底部深褐椭圆阴影（#1A1305，径向 alpha 渐变）"组件。
3. **名称条**：新增"深蓝黑 #2C313A 名称条"组件。
4. **页签激活/非激活**：规范断言正确（激活粉/未激活灰，贴图两态切帧）。
5. **按钮三态派生**：normal→pressed(压暗)/mouseover(提亮) 规则验证可用。
