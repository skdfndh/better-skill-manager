"""仅检查公开入口的引用契约及中文简介，不扫描或修改用户技能库。"""

import importlib.util
import json
import re
import os
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("curated_release_server", REPO / "server.py")
SERVER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = SERVER
SPEC.loader.exec_module(SERVER)


class ChineseSummaryTests(unittest.TestCase):
    def test_short_chinese_overrides_generic_name(self):
        for name, description in [
            ("writing-workflow", "根据语言与目标选择中文润色或中英文去模板表达专长。"),
            ("pdf", "只在本地提取扫描文档文字。"),
            ("find-skills", "维护本次任务选定的技能集合。"),
        ]:
            with self.subTest(name=name):
                self.assertEqual(SERVER.summarize_skill_zh(name, description), description)

    def test_length_boundary_and_outer_whitespace(self):
        description = "中" * 35
        self.assertEqual(SERVER.summarize_skill_zh("pdf", description), description)
        self.assertEqual(SERVER.summarize_skill_zh("pdf", "  简短中文用途  "), "简短中文用途")
        self.assertEqual(SERVER.summarize_skill_zh("pdf", "中" * 36), "用于读取、处理或生成 PDF 文档。")

    def test_existing_fallbacks_remain_available(self):
        self.assertEqual(SERVER.summarize_skill_zh("pdf", "Read PDF documents"), "用于读取、处理或生成 PDF 文档。")
        self.assertEqual(SERVER.summarize_skill_zh("find-skills", "Discover agent skills"), "用于根据任务查找、筛选和安装合适的 AI 技能。")
        self.assertTrue(SERVER.summarize_skill_zh("unknown-tool", ""))


class EntryDependencyTests(unittest.TestCase):
    def test_local_references_or_declared_runtime_dependencies(self):
        definitions = json.loads((REPO / "skills/runtime-dependencies.json").read_text(encoding="utf-8"))
        root = (REPO / "skills").resolve()
        for name, dependencies in definitions.items():
            for path in (root / name).rglob("*.md"):
                for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    if target.startswith(("https:", "http:")):
                        continue
                    resolved = (path.parent / target.split("#", 1)[0]).resolve()
                    with self.subTest(entry=name, reference=target):
                        self.assertTrue(resolved.is_relative_to(root), "引用离开了技能源码目录")
                        if not resolved.is_file():
                            relative = resolved.relative_to(root)
                            self.assertEqual(relative.parts[-1], "SKILL.md")
                            self.assertEqual(len(relative.parts), 2)
                            self.assertIn(relative.parts[0], dependencies, "缺失引用没有声明为外部运行依赖")


@unittest.skipUnless(os.name == "nt", "目录联接需要 Windows")
class ManagedLinksTests(unittest.TestCase):
    def test_reconcile_and_deploy_register_only_verified_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            library = root / "library"
            agent = root / "agent"
            shared = root / "shared"
            for path in (library, agent, shared):
                path.mkdir()
            config = {
                "library_path": str(library),
                "roots": [{"id": key, "label": key, "path": str(path)}
                          for key, path in (("skill-shelf-library", library), ("agent", agent), ("shared", shared))],
                "deploy_targets": [{"id": "agent", "label": "agent", "path": str(agent)}],
            }
            paths = {key: root / (key + ".json") for key in (
                "CONFIG_PATH", "CACHE_PATH", "REPORT_PATH", "IMPORT_PLAN_PATH", "DEPLOY_PLAN_PATH",
                "DEPLOY_RESULT_PATH", "MANAGED_LINKS_PATH", "RECONCILE_RESULT_PATH")}
            with patch.multiple(SERVER, **paths):
                SERVER.write_json_atomic(SERVER.CONFIG_PATH, config)
                def add_skill(name):
                    path = library / name
                    path.mkdir()
                    (path / "SKILL.md").write_text(f"---\nname: {name}\ndescription: 示例\n---\n", encoding="utf-8")
                    return path

                first = add_skill("one")
                SERVER.create_directory_junction(first, shared / "one")
                SERVER.write_managed_links([{"target_id": "shared", "directory": "one",
                    "source_path": str(first), "destination_path": str(shared / "one")}])
                self.assertEqual(SERVER.reconcile_missing_links()["summary"]["linked"], 1)
                self.assertEqual(len(SERVER.read_managed_links()), 2)
                add_skill("two")
                self.assertEqual(SERVER.apply_deploy_plan()["summary"]["linked"], 1)
                self.assertEqual(len(SERVER.read_managed_links()), 3)
                before = SERVER.MANAGED_LINKS_PATH.read_bytes()
                self.assertEqual(SERVER.reconcile_missing_links()["summary"]["linked"], 0)
                self.assertEqual(SERVER.MANAGED_LINKS_PATH.read_bytes(), before)
                first.rename(root / "offline")
                result = SERVER.reconcile_missing_links()
                self.assertEqual(result["summary"]["orphan_links_detected"], 2)
                self.assertTrue(SERVER.is_reparse_point(agent / "one"))
                self.assertTrue(SERVER.is_reparse_point(shared / "one"))
                SERVER.MANAGED_LINKS_PATH.write_text("{}", encoding="utf-8")
                with self.assertRaises(ValueError):
                    SERVER.reconcile_missing_links()
                self.assertEqual(SERVER.MANAGED_LINKS_PATH.read_text(encoding="utf-8"), "{}")


if __name__ == "__main__":
    unittest.main()
