"""从本目录的 Markdown 表格和指定 Git 快照生成离线检索页，无第三方依赖。"""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from contextlib import nullcontext
from 版本记录 import index_rows, markdown, merge, read_rows, replace_file, writer

ROOT = Path(__file__).resolve().parent
SOURCES = (
    ("双仓 083", "XiaoYe-MS-Client", "68fc8d8d", "IO/UITypes"),
    ("归档 282", "XiaoYe-MS-Client", "d486984e", "IO/UITypes"),
    ("独立 083", "XiaoYe-083", "ac6543a", "client/IO/UITypes"),
)
# 表格栏目按二级标题前缀标识，保持页面筛选与文档同步。
DOCS = {
    "客户端UI目录.md": {"客户端目录": "目录", "资源根": "目录", "功能索引": "功能", "双仓": "双端"},
    "版本配色与布局.md": {"先判": "布局", "画布": "布局", "配色": "配色", "布局": "布局"},
    "开发问题与版本经验.md": {"": "复盘"},
}
ALIASES = dict(pair.split("=", 1) for pair in """
AddonEquip=附加装备 Admin=管理 Alliance=联盟 AllianceGrade=联盟等级 AndroidEquip=机器人装备
AnvilDialog=铁砧 AriantMatch=阿里安特竞技 Auction=拍卖行 BagWindow=收纳背包
BattleStats=战斗统计 BeautySalon=美容室 BossHP=首领血条 BreakthroughStone=突破石
BuffList=增益列表 CashBuyConfirm=商城购买确认 CashGachapon=商城抽奖 CashShop=现金商城
Channel=频道 CharInfo=角色资料/个人情报 CharSelect=选角 Chat=聊天 ChatBar=聊天栏
ChatEmoticon=聊天表情 ClientInfo=客户端信息 Clock=时钟 ColorPrism=染色棱镜
CombatAssist=战斗辅助 ComboCounter=连击 CommonCreation=创角 ContentsShortcut=内容快捷
CooldownList=冷却列表 DailyCheckin=每日签到 DailyGift=每日礼物 DamageRank=伤害排行
DamageSkinPicker=伤害皮肤 DeathNotice=死亡复活 Delivery=快递 ElementRevolver=元素
EnchantUnified=统一强化 EnergyBar=能量条 Enhance=强化 EquipInventory=装备栏
Event=活动 Familiar=怪怪 Family=家族 FamilyTree=家族树 Force=力量
GMCommandList=管理员命令 GameHelper=游戏助手 Gender=性别 Guild=公会
GuildBBS=公会公告板 GuildBoss=公会首领 GuildSkill=公会技能 HexaMatrix=六转矩阵
Inheritance=传承 ItemInventory=背包/道具栏 Joypad=手柄 KeyConfig=键位/键盘
Login=登录 LoginNotice=登录公告 LoginWait=登录等待 Logo=开场标志 MTS=交易系统
Maker=制作 MapInfoPanel=地图信息 MapMobPanel=地图怪物掉落 MapSearchPanel=地图搜索
MapleTV=电视 Medal=勋章 Megaphone=喇叭 Memo=便笺 Merchant=商人摊位
MesoMarket=金币市场 Messenger=聊天信使 MiniMap=小地图 Minigame=小游戏
MiscShells=杂项窗口/任务提示/举报/改名/转服/宏 MonsterBook=怪物手册 MonsterCarnival=怪物嘉年华
MyHome=我的小屋 MysticBadge=徽章 NewYearsCard=贺年卡 Notice=提示
NpcTalk=NPC对话 OptionMenu=设置选项 PartyRace=组队竞赛 PartySearch=组队搜索
PetEquipPick=宠物装备选择 Plant=植物 PotionJar=药水罐 QuestAlarm=任务提示
QuestLog=任务日志 QuickslotConfig=快捷格设置 Quit=退出 RaceSelect=职业选择
RecommendWorld=推荐区服 Region=地区 RemoteGachapon=远程抽奖 RpsGame=猜拳
ScrollQuality=卷轴品质 Shop=NPC商店 SideIconBar=侧栏图标 SkillBook=技能书
SoftKey=软键盘 Special=特殊 StatsInfo=角色属性/能力值 StatusBar=底栏/总菜单
StatusMessenger=状态消息 Storage=仓库 StoreBank=雇佣商店取回 TemporaryStatView=临时状态
TermsOfService=服务条款 TotemEquip=图腾 Trade=交易 TreasureBox=宝箱
UserList=名单/好友 VMatrix=五转V矩阵 VegaSpell=卷轴魔法 ViciousHammer=锤子
ViewAllChar=全部角色 Wedding=婚礼 WindowCashShop=窗口商城 WitchForest=魔女森林
WorldMap=世界地图 WorldSelect=选区/世界
""".split())
# 辅助文件按名称增加查询词，匹配不表示已启用该资源。
HINTS = {
    "Pet": "宠物", "Equip": "装备", "Bag": "背包", "Trunk": "仓库", "StorageBag": "收纳",
    "Skill": "技能", "VCore": "五转核心", "VMatrix": "五转矩阵", "Hexa": "六转矩阵",
    "Hud": "底栏", "Login": "登录", "WorldMap": "世界地图", "MiniMap": "小地图",
    "Shop": "商店", "Key": "键位", "Quickslot": "快捷格", "Tooltip": "提示框",
    "Boss": "首领", "Buff": "增益", "Stats": "属性", "Inventory": "背包",
}


def scan_docs():
    for filename, prefixes in DOCS.items():
        heading = ""
        header = []
        for line in (ROOT / filename).read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("## "):
                heading, header = line[3:], []
            if not line.startswith("|"):
                continue
            cells = [v.strip().replace("`", "") for v in line.strip("|").split("|")]
            if not header:
                header = cells
                continue
            if len(header) != len(cells):
                raise ValueError(f"{filename} 表格列数有误 {line}")
            if all(re.fullmatch(r":?-+:?", v) for v in cells):
                continue
            tag = next(tag for start, tag in prefixes.items() if heading.startswith(start))
            yield [tag, heading, header, cells]


def scan_code(base, source):
    label, folder, commit, sub = source
    repo = base / folder

    def git(*args, data=None):
        return subprocess.run(["git", "-C", str(repo), *args], input=data,
                              stdout=subprocess.PIPE, check=True).stdout

    names = git("ls-tree", "-r", "-z", "--name-only", commit, "--", sub).decode().split("\0")
    paths = [p for p in names if p.endswith((".cpp", ".inl", ".h"))]
    if not paths:
        raise ValueError(f"{label} 找不到 {sub}")
    batch = "".join(f"{commit}:{p}\n" for p in paths).encode()
    blobs = git("cat-file", "--batch", data=batch)
    pos, groups = 0, {}
    for path in paths:
        meta, start = blobs.index(b"\n", pos), pos
        _, kind, size = blobs[start:meta].split()
        if kind != b"blob":
            raise ValueError(path)
        pos = meta + 1 + int(size) + 1
        code = blobs[meta + 1:pos - 1].decode("utf-8-sig", errors="replace")
        stem = PurePosixPath(path).stem
        files, symbols = groups.setdefault(stem, ([], set()))
        files.append(path)
        for pattern in (r"(?m)^\s*(?:class|struct)\s+(UI\w+)\s*(?:final\s*)?[:{]",
                        r"\bTYPE\s*=\s*(?:UIElement::)?Type::(\w+)",
                        r'"([\w.-]+\.img)"', r'#include\s+"(?:[^"]*/)?([\w.-]+\.inl)"'):
            symbols.update(re.findall(pattern, code))
    if pos != len(blobs):
        raise ValueError("Git 输出长度不符")
    for stem, (files, symbols) in sorted(groups.items(), key=lambda v: (not any(
            p.endswith(".cpp") for p in v[1][0]), v[0])):
        alias = ALIASES.get(stem[2:], "") if stem.startswith("UI") else ""
        if not alias:
            alias = " ".join(dict.fromkeys(v for k, v in HINTS.items() if k in stem))
        yield [label, commit, repo.as_posix(), stem, alias, files, sorted(symbols - {stem})]


def saved_code(raw):
    records = json.loads(raw)
    expected = {label: (commit, sub) for label, _, commit, sub in SOURCES}
    seen, code = set(), []
    for r in records:
        if not isinstance(r, list) or len(r) not in (4, 5, 7):
            raise ValueError("索引内嵌记录格式有误")
        if len(r) != 7:
            continue
        label, commit, _, stem, _, paths, symbols = r
        if (not all(isinstance(x, str) for x in r[:5]) or not isinstance(paths, list)
                or not isinstance(symbols, list) or not all(isinstance(x, str) for x in paths + symbols)):
            raise ValueError("源码记录格式有误，请完整重建")
        if label not in expected or commit != expected[label][0] or not paths:
            raise ValueError("源码快照版本有变，请完整重建")
        for path in paths:
            if (not path.startswith(expected[label][1] + "/") or PurePosixPath(path).stem != stem
                    or (label, path) in seen):
                raise ValueError("源码路径重复或与窗口不符")
            seen.add((label, path))
        code.append(r)
    counts = {label: sum(owner == label for owner, path in seen) for label in expected}
    if counts != {"双仓 083": 376, "归档 282": 343, "独立 083": 79}:
        raise ValueError("历史源码快照文件数不符，请检查快照并完整重建")
    return code


def build(options):
    page = ROOT / "index.html"
    ledger = ROOT / "版本增量.md"
    template = page.read_text(encoding="utf-8")
    original = ledger.read_text(encoding="utf-8")
    rows, current = read_rows(original)
    result = []
    if options.record:
        result = merge(rows, current, options.payload)
    updated = markdown(rows)
    # 写前从输出反向解析，保证本轮数据可被下轮完整读取。
    _, current = read_rows(updated)
    docs = list(index_rows(current)) + list(scan_docs())
    before, marker, rest = template.partition('<script type="application/json" id="data">')
    raw, end, after = rest.partition("</script>")
    if not marker or not end:
        raise ValueError("页面缺少数据标记")
    if options.docs_only or options.record:
        code = saved_code(raw)
    else:
        code = [row for src in SOURCES for row in scan_code(options.base, src)]
    data = "\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + ","
                     for row in docs + code).rstrip(",").replace("<", r"\u003c")
    output = before + marker + "[\n" + data + "\n]" + end + after
    if options.check:
        if output != template:
            raise ValueError("索引与文档不同步，请重新构建")
    elif not options.dry_run:
        if template != page.read_text(encoding="utf-8") or original != ledger.read_text(encoding="utf-8"):
            raise ValueError("文件在构建时已变化，请重试")
        if updated != original:
            replace_file(ledger, updated)
        try:
            replace_file(options.out, output)
        except OSError:
            if updated != original and ledger.read_text(encoding="utf-8") == updated:
                replace_file(ledger, original)
            raise
    if result:
        print(("预览，未写入 " if options.dry_run else "") + "，".join(result))
    print(f"{len(docs)} 条文档记录（含 {len(current)} 条有效增量），"
          f"{len(code)} 组源码，{sum(len(r[5]) for r in code)} 个文件")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path("E:/project"), help="客户端仓库所在的父目录")
    parser.add_argument("--out", type=Path, default=ROOT / "index.html")
    parser.add_argument("--docs-only", action="store_true", help="复用页面内的固定源码快照")
    parser.add_argument("--record", choices=["-"], help="从标准输入补录 JSON，自动刷新文档索引")
    parser.add_argument("--dry-run", action="store_true", help="预览补录，不写文件")
    parser.add_argument("--check", action="store_true", help="只检查索引一致性")
    options = parser.parse_args()
    canonical = options.out.resolve() == (ROOT / "index.html").resolve()
    if options.record and (not canonical or options.check):
        parser.error("--record 不能配合其他输出位置或 --check")
    if options.dry_run and not options.record:
        parser.error("--dry-run 需要 --record -")
    if not canonical and options.out.suffix.lower() != ".html":
        parser.error("--out 需要 HTML 文件")
    if options.record:
        options.payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    writing = canonical and not (options.check or options.dry_run)
    with (writer(ROOT) if writing else nullcontext()):
        build(options)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"构建中止，{exc}")
