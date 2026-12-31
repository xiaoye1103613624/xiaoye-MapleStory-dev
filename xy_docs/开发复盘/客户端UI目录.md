# 客户端 UI 目录与功能速查

后续窗口、路径与版本差异查 [版本增量](版本增量.md)，按 [维护规范](维护规范.md) 自动补录。下文保留历史快照。

[打开离线检索](index.html) · [复盘与验收范围](开发问题与版本经验.md) · [配色与布局明细](版本配色与布局.md)

下面的源码路径以双仓 083 客户端 68fc8d8d 为基准，服务端 84d91492c2。窗口名默认在 `IO/UITypes/` 查同名 cpp 和 h。资源列是逻辑节点或加载入口，省略 UI 根。入口存在不代表业务开放。搜索示例有 `仓库 批量`、`宠物 524`、`UIWindow2.img`、`VMatrix223Panel`、`NPCShopHandler`。要区分工程，切换索引的源码范围。

## 客户端目录 · 从症状找文件

| 先查什么 | 目录或入口 | 用途与下一步 |
| --- | --- | --- |
| 工程边界 | E:/project/XiaoYe-MS-Client 与 E:/project/XiaoYe-MS-Server | 083 为本次双仓快照，282 是同仓归档。查归档用 git show 加提交号。E:/project/XiaoYe-083/client 是单独项目，目录和可用窗口都不同 |
| 窗口没有打开 | IO/UIStateLogin.cpp、IO/UIStateGame.cpp、IO/UIStateCashShop.cpp | 先选登录、游戏、商城场景。查注册、创建、打开条件及同类窗口互斥 |
| 窗口类型与事件 | IO/UIElement.h、IO/UI.cpp、IO/Window.cpp | 从 Type 和窗口类查激活、层级、焦点、鼠标键盘路由。拖动再查 IO/UIDragElement.h |
| 菜单、快捷键与底栏 | IO/HudActionCatalog.h、IO/HudActionDispatch.inl、IO/UIStateGame.cpp | 从 hud.action.* 文本追动作 id、组、icon083、icon282、menu282 和实际分发。图标号和执行动作分开查 |
| 窗口主体与拆分文件 | IO/UITypes/*.cpp、*.h、*.inl | 查 draw、send_cursor、button_pressed 和被包含的子文件。小窗可合在 UIMiscShells.h。看不到同名 cpp 时先查类名和 include |
| 按钮、说明框、浮层 | IO/Components/MapleButton、TwoSpriteButton、AreaButton、EquipTooltip、ItemTooltip、SkillTooltip、MapTooltip | 检查各状态纹理、文字测宽、origin、命中与浮层避让。共用部件改动要回看其它调用方 |
| 松散图片与布局 | 源码 UI/ 下的 Creation、MapInfo、MapMobDrops、MapSearch、MapSide、SideIcons、SysOpt，另查 assets/ | 从相应加载调用找散图和布局。运行时 Data/UI 属于游戏数据，使用另一套定位逻辑 |
| 绘制与主题 | Graphics/、Util/UiAssetResolve.cpp、Util/InfoBarStyle.h、IO/UITypes/NativeUI282.h | 从主题分支追 cms_*、cms_canvas、canvas_for，检查实际加载组、画布来源和回退。类名后缀仅供查找 |
| 中文英文、字体 | locale/zh-CN.ini、locale/en-US.ini、Util/Locale.cpp、fonts/ | 按键名反查所有使用点，确认文字来自翻译表、运行数值或原图。英文宽度、数字增长、换行和裁切单列 |
| 游戏数据与道具 | 源码 Data/、Character/Inventory、Gameplay/ | ItemData、SkillData 等为 C++ 数据类。功能显示不对时沿物品实例、角色状态和游戏逻辑追溯 |
| 发收包与业务 | Net/Packets/、Net/Handlers/、Net/PacketSwitch.cpp | 客户端发包查符号，回包查注册与 Handler。同一个源文件可能放多个包或本地结构 |
| 服务端与存档 | XiaoYe-MS-Server/gms-server/src/main/java/org/gms/net/PacketProcessor.java | 服务端从注册查处理类，再看业务、事务和持久化。以实际分支为准，别把同名客户端处理类当成服务端 |
| 回归与证据 | tools/sysopt/、tests/、xy_docs/282单界面/、服务端 xy_docs/项目总控/ | 282单界面 内有大量“国服”专题。按 G 编号关联 D:/Maple083/reports。查原图、运行图、交互与服务端结果各自的证据 |

## 资源根 · 按目录结构再分地区和构建

| 适用范围 | 根目录与配置 | 选择方法和限制 |
| --- | --- | --- |
| 083 桌面基础数据 | E:/MXD/BeiDou-Client-xy/Data/，XY_DATA_DIR、data.dir、data.format | Util/Resource/ResourceService.cpp、ResourceLocator.cpp、Backends.cpp。auto 或指定 img、nx、wz。IMG 看目录树，NX/WZ 看对应包。可用候选按探测得分选，同分先取环境、配置、程序目录及 Data、父目录及 Data、工作目录及 Data |
| 083 数据分区 | Data/UI、Map、String、Character、Item、Skill、Npc、Mob、Etc 等逻辑根 | 窗框按钮查 UI，场景和地理查 Map，名称查 String，角色外观查 Character，道具与技能图标再查 Item、Skill。NPC 或怪物形象查 Npc、Mob。核对加载格式后再定物理文件 |
| CMS 223 国服 | D:/MXD223/冒险岛online/Data，Util/Cms223Data.h。223 按本机资源目录标识，未核 EXE 补丁号 | XY_CMS223_DATA 优先，其次工作目录 themes/cms223.path 首行 UTF-8。路径指向 Data。读取有缓存，不能仅凭配置文件内容判断已生效 |
| TMS 282.5 台服 | E:/download/TMS282.5/282/Data，IO/UITypes/InfoBar282.h、Util/Login282Assets.h | XY_TMS282_DATA、工作目录 themes/282.path、本机 %LOCALAPPDATA%/Maple083/themes/282.path。检查具体入口的选取结果和完整基础包 |
| CMS 223 与 TMS 282.5 分卷 | Data/UI/UI_000.wz → 窗口 .img → 节点 → _outlink → 实际归属包的 _Canvas/_Canvas_NNN.wz | 先查定义、原点和状态，跟随实际引用到对应版本的图集。跨 IMG 和 Map、Etc 等跨目录依赖按目标归属走。不能按文件序号猜画布或全局同名替换 |
| 083 登录选源 | Util/Login282Assets.h、Util/Cms223Data.h | 登录五卷整组核对，国服优先，失败再尝试台服，均不可用走恢复界面。进入游戏后各窗各判，部分 HUD 仍依赖完整台服基础包 |
| 083 场景主题与实际取图 | Util/InfoBarStyle.h 的 requested() 固定 Tms282，current() 在资源不可用时回到 Classic | 旧 ui.theme 仅保留设置兼容。高版框架内各窗口可加载 CMS 223 资源，不能据此推断有三套可切换皮肤 |
| 282 归档运行 | MapleStory.cpp、Util/Resource/FieldArchive282.h | XY_TMS282_ONLY 构建依赖自己的主题。查场景时留意 Map/Map/MapN。勿把 083 的可选补件逻辑带入该分支 |
| Android 登录预览 | /sdcard/Android/data/com.maple.msclient/files/，tools/android/Test-AndroidLab.ps1、Start-AndroidCmsLogin.cmd | 设备端有最小 Data、CMS223 或 TMS282、themes/*.path、fonts、locale、xy-config.yaml。检查设备路径与包内文件，桌面盘符不能直接用 |
| 独立 XiaoYe-083 | E:/project/XiaoYe-083/client/IO/UITypes/，经典 083 对照基线为 E:/MXD/BeiDou-ClientV17.7/Data（本地 IMG） | 查本工程注册表和加载入口。任务提示 UIQuestAlarm 有独立 cpp。与双仓运行目录和验收分开 |

## 资源根 · G1829 隔离国服 223 后的实际回退

按 [来源与回退清单](D:/Maple083/reports/G1829-cms-trace/资源来源与回退.csv) 核对。国服可用时 31 项来源标记命中 CMS 223。下表记录隔离国服目录后的结果。统计反映资源来源，功能与交互单独验收。

| 后备结果 | 涉及窗口 | 注意点 |
| --- | --- | --- |
| 22 项确认 TMS 282.5 | 登录表单、底部状态栏、总菜单、左侧通知图标、左侧箭头、拼图盒、拼图收藏、快捷面板、增益收藏夹、道具宝宝、宝宝图标、拼图碎片图标、六转矩阵、技能加点、技能宏、称号与勋章、图腾、宠物拾取排除、装饰、道具栏、本人属性、仓库 | 保留台服依赖。加载来源一致也需检查状态、原点和操作 |
| 3 项回到旧编辑器 | 技能序列、技能提示栏、链接技能 | 功能和输入需重新核对 |
| 5 项只确认未使用国服 | 小地图、世界地图、区域图、键盘、快捷格 | 本轮日志未列出后备版本，不能据此认定来自台服 |
| 1 项无来源输出 | 商店 SHOP | 核主窗与购买弹窗各自的依赖 |
| 链接技能三态图标 LINKICON | 国服可用时 107/111 组完整，隔离后国服三态 0/111 | 单列统计，未计入上述 31 项。只反映国服图标覆盖 |

## 功能索引 · 登录、底栏、地图与角色

| 中文功能与别名 | 窗口或调用处 | 资源或辅助文件 | 容易走错的地方 |
| --- | --- | --- | --- |
| 登录、标题、公告 | UILogo、UILogin、UILoginWait、UILoginNotice | Login.img/Title_new、LoginBack.img、Login282Assets.h | 先查登录场景与整组资源，再对输入、等待与返回 |
| 区服、频道、选角、创角 | UIRegion、UIWorldSelect、UIChannel、UICharSelect、UIRaceSelect、UICommonCreation | Login.img/CharSelect、UI/Creation | 区服、频道、角色列表和创建各有状态。职业许可仍取 083 |
| 底栏、血蓝条、经验、总菜单 | UIStatusBar、HudAssets223.inl、HudActionCatalog.h | StatusBar3.img/main、UITotalMenu.img | 按地区重查 menu/buttonInfo。国服 103 隐私、107 怪怪，台服 103 怪怪 |
| 键盘、键位、手柄、快捷格 | UIKeyConfig、UIJoypad、UIQuickslotConfig、KeyAssets223.inl、QuickslotLayout.inl | StatusBar3.img/KeyConfig、UIQuickSlot.img/quickSlot | 图标编号、键码、角色保存的八个触发键分层查。父窗确认与独立保存有区别 |
| 小地图、世界地图、地理 | UIMiniMap、UIWorldMap、MiniMap282.h、WorldMap282.h、MapAssets223.inl | UIMap.img、MapHelper.img、Map/WorldMap/ | 面板、地图内容、人物点可以分属不同包，国服这组小地图从 UIMap 找 |
| 地图信息、怪物掉落、搜索 | UIMapInfoPanel、UIMapMobPanel、UIMapSearchPanel | UI/MapInfo、UI/MapMobDrops、UI/MapSearch、UI/MapSide | 侧窗与主地图分开定位 |
| 侧栏、任务灯泡、内容快捷、公告 | UISideIconBar、UIContentsShortcut、SideNotice282.h | UIWindowBT.img/QuestBulb/BtBulbOpen、ContentsShortcut.img、BasicEff.img/MainNotice | 区分通知、活动按钮、任务本体 UIQuestLog |
| 本人属性、能力值、AP、小屋 | UIStatsInfo、Stats282Window.h、Stats282View.inl、UIMyHome | UICharacterInfo.img/common/main、common/detailStat、local/detail、local/detailStat | 另一角色资料先查 UICharInfo。回家和自家管理由当前身份与地图决定 |
| 聊天、表情、消息 | UIChat、UIChatBar、UIChatEmoticon、UIStatusMessenger | ChatBar282.h、locale/ | 区分输入栏、聊天记录和系统短消息 |
| 系统设置、分辨率、退出 | UIOptionMenu、UIQuit、IO/Window.cpp | UI/SysOpt、tools/sysopt/ | 选项值、应用、保存和重开后的画面分开核对 |
| NPC 对话、任务、任务提示 | UINpcTalk、UIQuestLog、UIMiscShells.h | 按 UIQuestAlarm、Quest、Npc 和场景注册查 | 任务脚本、任务目标、提示浮窗、商店是不同链路 |

## 功能索引 · 道具、装备、技能

| 中文功能与别名 | 窗口或调用处 | 资源或辅助文件 | 容易走错的地方 |
| --- | --- | --- | --- |
| 背包、道具栏、装饰、搜索 | UIItemInventory、ItemInventory282.h、BagGrid282.h | UIInventory.img | 紧凑与展开分别查。装饰筛选复用原物品格 |
| 装备、时装、机器人装备 | UIEquipInventory、UIAndroidEquip、Equip282Window.h、EquipDeco282.h | UIEquip.img、UIEquip.img/Deco/AndroidTab/button | 机器人杂货店交易进入 UIShop |
| 宠物、三宠、药水、例外名单 | UIEquipInventory、UIPetEquipPick、PetTab282.h、PetException282.h、PetOptions282.h | UIEquip.img/Equip/PetTab、UIEquip.img/Equip/Exception | 出战、穿戴、喂食分别查。坐标图号与业务格位各自映射 |
| 美容室、外观、称号、伤害皮肤 | UIBeautySalon、UIDamageSkinPicker、BeautyRoom223.h、EquipTitle282.h、DecoDamage282.h | UIEquip.img/Deco/BeautyRoom、UIWindow4.img/Equip/titleSkin | 称号与伤害皮肤入口分开。预览与实际换装分别验 |
| 图腾、珠宝、附窗 | UITotemEquip、UIAddonEquip、UIEquipInventory | UIEquip.img、附窗布局 | 珠宝键 5250 不能当成图腾槽。附窗停靠要检查小屏 |
| 仓库、仓储、批量存取 | UIStorage、Trunk282.h、Trunk282Grid.h、TrunkOpen.h | UIInventory.img/Trunk | 分开查 NPC 开仓和背包直开，批量操作有会话限制 |
| 收纳袋、收纳背包、清空取回 | UIBagWindow、StorageBag223.h、StorageBag223.inl | UIInventory.img/Bag/New、旧版 Bag.img/Bag | 取回当前分类所有页。商店雇佣结算另查 UIStoreBank |
| 商店、兑换券、机器人杂货店 | UIShop、NpcShop223.inl、ShopPurchase223.h | UINpcShop.img/popup/Buy/mid_buyForMeso、mid_buyForCoin1 | 区分打开来源、购买和出售。先核可用余额 |
| 装备强化、咒语痕迹、星力 | UIItemInventory → UIEnchantUnified、UIScrollQuality、ScrollQualityState.h | Enchant.img | G1829 背包按钮与强化窗分别查。4001832 走卷轴，4001839 打开星力。强化窗暂用已导入图 |
| 首领奖励、全部领取 | UIItemInventory | UIInventory.img/BossReward | 4×8 仅为可见位置。入口待核，地面掉落、通关暂存与结晶另查 |
| 技能书、SP 加点、宏 | UISkillBook | UIWindow2.img/Skill、SkillEx、SkillZero、Skill/macro、UIWindow4.img/Skill/skillPoint | 旧 UIWindow.img/Skill 与项目组合窗分开。按职业、子页和实际调用确认 |
| 链接技能、传授、序列 | UISkillBook、SkillBookLinks.inl、SkillBookSequence.inl | UILinkSkill.img/NewLinkSkill、SkillSequence.img/main | 编辑交互和施放行为分别验 |
| 技能收藏、冷却提醒、增益书签 | UISkillBook、SkillBookFavorites.inl、SkillBookAlarms.inl、UICooldownList、UIBuffList | UIWindow2.img/CooltimeEndAlarmInventory、StatusBar3.img/BuffSetting/favoriteBuffSetting | 冷却提示与 Buff 书签分开查 |
| 五转、V 矩阵、核心、制作 | UIVMatrix、VMatrix223Panel.inl、VMatrix223Inventory.inl、VMatrix223Books.h | VMatrixUI.img/VMatrix、VMatrix_Craft、VMatrix_Mycore | 台服是 main 分组面板。国服库存、制作和我的核心各自一套坐标 |
| 六转、HEXA 矩阵、属性 | UIHexaMatrix | HexaMatrixUI.img | 查技能页、属性页及各弹窗，不能从等宽主框推定子页一致 |

## 双仓 083 · 从窗口查双端处理

| 功能与窗口 | 客户端请求 → 回包处理 | 服务端处理 | 判断依据 |
| --- | --- | --- | --- |
| 仓库单件存取 UIStorage | StorageStorePacket、StorageTakePacket → StorageHandler | StorageHandler | NPC 场景先确认有效会话 |
| 背包直开仓库 UIItemInventory → UIStorage | trunk_open::request、OpenPacket → TrunkOpenHandler | BagTrunkHandler | OpenPacket 在 Net/Handlers/StorageHandlers.cpp |
| 批量仓库 UIStorage | TrunkBatchPacket → TrunkBatchHandler | TrunkBatchHandler | TB01 仅用于背包直开场景 |
| 收纳取回 UIItemInventory → UIBagWindow | BagWindowPacket::withdraw_all → BagWindowHandler | BagWindowHandler、BagWithdrawAll | G1826 复核当前分类快照 |
| 雇佣商店取回 UIStoreBank | FredrickGetAllPacket → FredrickHandler、FredrickMessageHandler | FredrickHandler | 查寄存物与结算。退出 FredrickExitPacket 不保证独立回包 |
| NPC 商店兑换 UIShop | NpcShopActionPacket → ConfirmShopTransactionHandler，开店看 OpenNpcShopHandler | NPCShopHandler | G1828 可用券 4310000 |
| 机器人商店 UIEquipInventory、UIItemInventory → UIShop | android_shop::request → AndroidShopHandler，交易走 NpcShopActionPacket | AndroidShopHandler、NPCShopHandler | 装备入口与交易窗口分开 |
| 雇佣商人摊位 UIMerchant | HiredMerchantOpenPacket、ShopBuyBundlesPacket → TradeHandler、HiredMerchantSpawnHandler | PlayerInteractionHandler | 摆摊、购买与取回分开 |
| 场景商城 UICashShop | EnterCashShopPacket、CashShopBuyPacket → SetCashShopHandler、CashShopOperationHandler | EnterCashShopHandler、CashOperationHandler | 查商城场景切换 |
| 窗口商城 UIWindowCashShop | CashShopWindowRequestCatalogPacket、CashShopWindowBuyPacket → CashShopWindowSyncHandler | CashShopWindowHandler | 查目录同步与购买 |
| 强化、星力 UIEnchantUnified、UIEnhance | EnhanceActionPacket → EnhanceResultHandler | EnhanceHandler、StarForceHandler.apply | 4001839 打开星力，操作 21 |
| 卷轴品质、咒语痕迹 4001832 UIEnchantUnified、UIScrollQuality | ScrollQualityActionPacket → ScrollQualityListHandler、ScrollQualityResultHandler | ScrollQualityHandler | 分清列表与结果 |
| 传承卷轴 UIItemInventory → UIInheritance | InheritActionPacket → InheritResultHandler | InheritHandler | 083 的 2538000 不能代表高版装备继承 |
| 五转 V 矩阵 UIVMatrix | VCoreActionPacket → VCoreListHandler、VCoreResultHandler | VCoreHandler | 核心实例、等级和可用槽分开 |
| 六转 HEXA UIHexaMatrix | HexaMatrixOperationPacket → HexaMatrixInfoHandler、HexaSkillUpdateHandler、HexaStatUpdateHandler、HexaActivateResultHandler | HexaMatrixHandler | 分辨技能、属性、激活结果 |
| 宠物出战 UIItemInventory | SpawnPetPacket → SpawnPetHandler | SpawnPetHandler | 核角色和出战顺序 |
| 现金宠物食品 524 UIItemInventory::PetFoodPrompt | UseCashItemBasicPacket → CashPetFoodResultHandler | UseCashItemHandler.feedPet | 查 524 现金食品，普通 PetFoodPacket 另查 |
| 轮回石碑 2430023 UIItemInventory、UISkillBook | UseItemPacket、UseSkillPacket → ModifyInventoryHandler、UpdateSkillHandler、ApplyBuffHandler | UseItemHandler、ReincarnationSupport.tryActivateConsume、SpecialMoveHandler、tryHandleSkill | 道具使用和新手页技能分查，轮回星火另查 |
| 怪怪 UIFamiliar | FamiliarActionPacket → FamiliarListHandler、FamiliarResultHandler | FamiliarHandler | 先核当前地区总菜单编号 |
| 金币市场 UIMesoMarket | MesoMarketActionPacket → MesoMarketBookHandler、MesoMarketOrdersHandler、MesoMarketResultHandler | MesoMarketHandler | 盘口、订单、结果分开 |

## 维护与查证

旧版问题先看 [开发复盘](开发问题与版本经验.md)。需要资源节点时先用 orange-wz MCP 查对应版本定义与画布，保留实际路径、origin、状态和依赖。本次 MCP 未连通，资源列取自源码及既有核验文档，没有重新打开原始包。路径来自本机，移机后以实际运行配置为准。

- 本机查完整来源可用 `git -C E:/project/XiaoYe-MS-Client grep -n -F UIStorage 68fc8d8d -- IO Net`。服务端同理，以 84d91492c2 查 BagTrunkHandler。归档客户端用 d486984e。
- 离线页面收录这三份表格和三个客户端快照 `IO/UITypes/` 内 Git 跟踪的 h、cpp、inl 文件。按同名文件归组，列出源码中的类名、Type、引用等线索。文件数量不代表可用业务数量。源码字符串含注释或候选路径，须再查生效条件。
- 更新时先校对人工表格，再核对 `构建索引.py` 中的仓库和提交，运行 `python -B 构建索引.py`。脚本只读指定 Git 提交和本目录文档，默认更新同目录 index.html，可用 `--out` 指定其他输出文件。离线检索本身无需 Python 或游戏资源。
