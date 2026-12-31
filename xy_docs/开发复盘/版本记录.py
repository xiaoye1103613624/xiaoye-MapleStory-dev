"""按工程和版本保存可检索的复盘记录。只读写技能源码仓的文档。"""
from contextlib import contextmanager
from datetime import date
from itertools import groupby
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import time
import unicodedata

SCOPE = ("工程", "业务", "系列", "构建")
FIELDS = ("分类", "对象", "发现", "做法", "状态", "依据")
TYPES = ("复盘", "目录", "功能", "双端", "配色", "布局")
STATES = ("待核", "源码", "资源核验", "静态取样", "离线验证", "实机验证", "联调", "部署")
TITLE = """# 按版本补录的开发与 UI 记录

[离线检索](index.html) · [补录规则](维护规范.md)

按工程、业务版本、资源系列、具体构建分组。组内同类同对象以最新编号为准，旧行保留供追溯。原始基线见三份专题。此页由构建索引脚本维护。
"""
HEADER = """| 编号 | 分类 | 对象 | 发现 | 做法与边界 | 状态 | 依据 | 日期 | 替代 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |"""
HEADERS = {
    "复盘": "复现条件与原因", "目录": "目录与节点", "功能": "窗口与入口",
    "双端": "双端处理", "配色": "色样与取样位置", "布局": "尺寸与坐标",
}


def clean(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("各字段须提供非空文本")
    value = value.strip()
    if re.search(r"[|<>\x00-\x1f]|\[.*\]\s*\(", value):
        raise ValueError("记录只接受单行纯文本，请去除表格分隔符、链接和 HTML 标签")
    if re.search(r"(?i)://[^/ ]+@|(?:token|password|secret|api[_-]?key|密码|令牌)\s*[:=：]"
                 r"|bearer\s+\S+|(?:gh[pousr]_|github_pat_)\w{12,}|[a-z]:[/\\]users[/\\]", value):
        raise ValueError("疑似含个人目录或敏感信息，请脱敏后再补录")
    return value


def key(row):
    def norm(s):
        return " ".join(unicodedata.normalize("NFKC", s).casefold().split())
    return tuple(norm(row[f]) for f in (*SCOPE, "分类", "对象"))


def validate(row):
    for field in (*SCOPE, *FIELDS):
        row[field] = clean(row[field])
    if any(" · " in row[f] for f in SCOPE):
        raise ValueError("版本字段不能包含分组标记")
    if row["分类"] not in TYPES or row["状态"] not in STATES:
        raise ValueError("未知分类或状态，请核对维护规范")
    if row["分类"] == "配色" and row["状态"] != "待核":
        if not re.search(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?(?![0-9a-fA-F])", row["发现"]):
            raise ValueError("已核配色需要 HEX 实测值")


def markdown(rows):
    parts = [TITLE]
    ordered = sorted(rows, key=lambda r: (key(r)[:4], r["编号"]))
    for _, group in groupby(ordered, lambda r: key(r)[:4]):
        items = list(group)
        parts.append("## " + " · ".join(items[0][f] for f in SCOPE) + "\n")
        parts.append(HEADER)
        for row in items:
            values = (row["编号"], *(row[f] for f in FIELDS), row["日期"], row["替代"] or "—")
            parts.append("| " + " | ".join(map(str, values)) + " |")
        parts.append("")
    return "\n".join(parts)


def read_rows(text):
    rows, scope = [], None
    for line_no, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            scope = line[3:].split(" · ")
        elif line.startswith("|") and line not in HEADER.splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not scope or len(scope) != 4 or len(cells) != 9:
                raise ValueError(f"版本增量.md 第 {line_no} 行格式错误")
            row = {**dict(zip(SCOPE, scope)), **dict(zip(FIELDS, cells[1:7])),
                   "编号": int(cells[0]), "日期": date.fromisoformat(cells[7]).isoformat(),
                   "替代": 0 if cells[8] == "—" else int(cells[8])}
            validate(row)
            rows.append(row)
    rows.sort(key=lambda r: r["编号"])
    current = {}
    for number, row in enumerate(rows, 1):
        old = current.get(key(row))
        if row["编号"] != number or row["替代"] != (old["编号"] if old else 0):
            raise ValueError(f"版本增量.md 修订链有误，检查编号 {number}")
        current[key(row)] = row
    if markdown(rows) != text:
        raise ValueError("版本增量.md 有手工修改或格式差异，已保留原文件，请先核查")
    return rows, current


def merge(rows, current, payload):
    batches = payload if isinstance(payload, list) else [payload]
    if not batches:
        raise ValueError("没有待补录内容")
    result, submitted = [], {}
    for batch in batches:
        if not isinstance(batch, dict) or set(batch) != {*SCOPE, "条目"}:
            raise ValueError("每组需提供工程、业务、系列、构建与条目")
        if not isinstance(batch["条目"], list) or not batch["条目"]:
            raise ValueError("条目必须为非空数组")
        for item in batch["条目"]:
            if not isinstance(item, dict) or set(item) - {"替代"} != set(FIELDS):
                raise ValueError("每项需提供分类、对象、发现、做法、状态、依据，可选替代编号")
            row = {**{f: batch[f] for f in SCOPE}, **item}
            validate(row)
            k = key(row)
            if k in submitted and submitted[k] != row:
                raise ValueError("同一批有多个不同版本的同一项，请先合并结论")
            submitted[k] = row.copy()
            old = current.get(k)
            same = old and all(old[f] == row[f] for f in ("发现", "做法", "状态"))
            if same and ("替代" not in item or row["依据"] == old["依据"]):
                result.append(f'跳过重复 #{old["编号"]}')
                continue
            previous = row.get("替代", 0)
            if type(previous) is not int or previous != (old["编号"] if old else 0):
                ref = f'#{old["编号"]}' if old else "无"
                raise ValueError(f'记录冲突，{row["对象"]} 当前编号为 {ref}，请核对版本与原证据')
            if old and old["状态"] != "待核" and row["状态"] == "待核":
                raise ValueError("待核线索不能替代已有证据，另记具体疑点")
            row.update(编号=len(rows) + 1, 日期=date.today().isoformat(), 替代=previous)
            rows.append(row)
            current[k] = row
            result.append(f'新增 #{row["编号"]}' + (f' 替代 #{previous}' if previous else ""))
    return result


def index_rows(current):
    ordered = sorted(current.values(), key=lambda r: -r["编号"])
    for row in ordered:
        scope = [row[f] for f in SCOPE]
        tag = row["分类"]
        title = "增量 · " + " · ".join([*scope, tag])
        header = ["对象", HEADERS[tag], "做法与边界", "状态与证据"]
        detail = f'#{row["编号"]} · {row["日期"]} · {row["状态"]} · {row["依据"]}'
        yield [tag, title, header, [row["对象"], row["发现"], row["做法"], detail], scope]


@contextmanager
def writer(root):
    """主会话串行写入。等待其他写入者退出，超时不接管其锁。"""
    path = root / ".补录.lock"
    for _ in range(100):
        try:
            stream = path.open("x", encoding="ascii")
            break
        except FileExistsError:
            time.sleep(0.1)
    else:
        raise ValueError("索引正在写入或遗留锁未核实，请稍后重试")
    try:
        with stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        path.unlink()


def replace_file(path: Path, text: str):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    # 同卷替换，避免在写入中断时留下半个文件。
    temp = NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8",
                              newline="\n", delete=False, prefix=".补录-", suffix=".tmp")
    try:
        with temp:
            temp.write(text)
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)
