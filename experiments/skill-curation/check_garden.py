"""在临时库验证 Skill Garden 的发现、导入、来源记录与重复预览。"""

import argparse
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

from test_curated_release import REPO, SERVER


def check(root: Path) -> None:
    expected = {p.parent.name for p in (root / "skills").glob("*/SKILL.md")}
    migrated = {p.parent.name for p in (REPO / "skills").glob("*/SKILL.md")} - {"f-d-u-d"}
    assert migrated <= expected and "f-d-u-d" not in expected, "迁移范围不符"
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        library = work / "library"
        stage = work / "stage"
        # 应用导入会清理暂存目录，必须使用独立副本。
        shutil.copytree(root / "skills", stage / "skills")
        with patch.object(SERVER, "read_settings", return_value={"library_path": library}), \
                patch.object(SERVER, "SOURCES_PATH", work / "sources.json"):
            preview = SERVER.register_source_preview("local", stage, {"type": "local"})
            rows = preview["candidates"]
            assert {r["name"] for r in rows} == expected and len(rows) == len(expected)
            assert all(r["existing_status"] == "new" for r in rows)
            result = SERVER.apply_source_preview(preview["preview_id"], rows)
            assert result["summary"]["imported"] == len(rows), result["summary"]
            records = SERVER.load_sources()
            for row in rows:
                name = row["name"]
                assert records[name]["relative_path"] == f"skills/{name}"
                assert records[name]["installed_hash"] == row["content_hash"]
            again = SERVER.preview_candidate_rows(root / "skills", {})
            assert len(again) == len(rows) and all(r["existing_status"] == "same_content" for r in again)
            print(f"导入与重复识别通过，共 {len(rows)} 项，其中迁移 {len(migrated)} 项。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("garden", type=Path, help="Skill Garden 仓库根目录")
    check(parser.parse_args().garden.resolve())
