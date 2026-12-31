"""使用独立副本做补录回归。本机 083 统一由 Invoke-Test.ps1 包住整轮。"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


def entry(build="91.1", **changes):
    item = dict(分类="布局", 对象="UIExample 常态 800×600", 发现="(10,20) 40×18",
                做法="命中待验", 状态="静态取样", 依据="演练 A")
    item.update(changes)
    return dict(工程="测试工程", 业务="083", 系列="CMS 91", 构建=build, 条目=[item])


class TestRecord(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for f in Path(__file__).parent.iterdir():
            if f.suffix in (".html", ".md", ".py"):
                shutil.copyfile(f, self.root / f.name)
        self.ledger = self.root / "版本增量.md"
        self.page = self.root / "index.html"
        from 版本记录 import TITLE
        self.ledger.write_text(TITLE, encoding="utf-8")
        self.run_tool(None, "--docs-only", "--base", "no-repos")

    def run_tool(self, data, *args, success=True):
        cmd = [sys.executable, "-B", "-X", "utf8", "构建索引.py", *args]
        if data is not None:
            cmd.extend(["--record", "-"])
        p = subprocess.run(cmd, cwd=self.root, input=json.dumps(data, ensure_ascii=False),
                           capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(p.returncode == 0, success, p.stderr + p.stdout)
        return p.stdout if success else p.stderr

    def files(self):
        return self.ledger.read_bytes(), self.page.read_bytes()

    def records(self):
        raw = self.page.read_text(encoding="utf-8").split('id="data">')[1].split("</script>")[0]
        return json.loads(raw)

    def test_versions_and_replay(self):
        before = self.files()
        other = entry()
        other.update(工程="另一工程")
        group = [entry(), entry("91.2"), entry(对象="UIExample 禁用 800×600"), other]
        self.run_tool(group, "--dry-run")
        self.assertEqual(before, self.files())
        self.run_tool(group)
        once = self.files()
        self.run_tool(group)
        self.run_tool(entry(依据="重复结论"))
        self.assertEqual(once, self.files())
        self.assertEqual(4, sum(len(r) == 5 for r in self.records()))
        self.run_tool(None, "--docs-only", "--check")

    def test_correct_evidence_and_promote(self):
        self.run_tool(entry(状态="待核"))
        fix = entry(状态="待核", 依据="证据纠正 B", 替代=1)
        self.run_tool(fix)
        self.run_tool(fix)
        self.run_tool(entry(替代=2, 依据="新证据 C"))
        self.assertIn("证据纠正 B", self.ledger.read_text(encoding="utf-8"))
        active = [r for r in self.records() if len(r) == 5]
        self.assertEqual(1, len(active))
        self.assertIn("新证据 C", active[0][3][-1])
        self.run_tool(entry(替代=3, 状态="待核"), success=False)
        self.run_tool(entry(替代=1, 发现="陈旧修订"), success=False)

    def test_reject_batch(self):
        before = self.files()
        for other, reason in (
                (entry(发现="其他", 替代=1), "同一批"),
                (entry("91.2", 发现="a|b"), "单行纯文本"),
                (entry("91.2", 依据=""), "非空文本"),
                (entry("91.2", 分类="配色"), "HEX"),
                (entry("91.2", 依据="token=sample"), "敏感信息"),
                (entry("91.2", 状态="未知"), "未知分类或状态")):
            error = self.run_tool([entry(), other], success=False)
            self.assertIn(reason, error)
            self.assertEqual(before, self.files())

    def test_concurrent(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(self.run_tool, [entry(), entry(), entry("91.3"), entry("91.4")]))
        self.assertEqual(3, sum(len(r) == 5 for r in self.records()))
        self.assertFalse((self.root / ".补录.lock").exists())

    def test_recover(self):
        old = self.page.read_bytes()
        self.run_tool(entry())
        self.page.write_bytes(old)
        self.run_tool(None, "--docs-only", "--check", success=False)
        self.run_tool(None, "--docs-only")
        self.run_tool(None, "--docs-only", "--check")
        self.assertEqual(1, sum(len(r) == 5 for r in self.records()))
        src = self.page.read_text(encoding="utf-8")
        missing = next(line for line in src.splitlines() if line.startswith('["双仓 083",'))
        self.page.write_text(src.replace(missing, ""), encoding="utf-8")
        before = self.files()
        self.run_tool(entry("91.2"), success=False)
        self.assertEqual(before, self.files())


if __name__ == "__main__":
    unittest.main(verbosity=2)
