# 参与贡献

感谢你愿意改进 Skill Shelf。提交改动前，请先说明遇到的问题或预期行为；涉及文件操作时，尽量描述对技能目录、目录联接和回收站的影响。

## 本地开发

需要 Windows 和 Python 3.10 或更新版本。在项目根目录运行：

    Copy-Item roots.example.json roots.json
    .\start.ps1

浏览器打开 http://127.0.0.1:8765。桌面版开发运行和打包说明见 README。

提交前至少运行语法检查：

    python -m py_compile server.py desktop_app.py

管理器及旧快照回归使用独立开发依赖，先安装再验证。

    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s experiments/skill-curation -p "test_*.py" -v

PyYAML 用于解析技能的 YAML 元数据，评分和使用记录脚本本身只需 Python 标准库。测试使用隔离合成数据，不写入真实使用日志。GitHub CI 分别执行管理器回归、旧版兼容回归和跨仓导入验证，并构建桌面程序。

## 技能源与集成验证

- 新技能、行为修订、运行依赖和技能自身测试提交到 [Skill Garden](https://github.com/skdfndh/skill-garden)。本仓库的 `skills/` 仅允许更新顶层说明。历史技能测试随快照保留。
- 集成版本由 [.github/workflows/ci.yml](.github/workflows/ci.yml) 的 `garden` 任务固定。更新时先验证技能库的提交，再同步工作流的完整提交号和文档中的版本链接。不要跟随可变分支。
- 在相邻目录检出该版本后执行下列第一条命令。脚本在临时目录检查导入、来源路径、内容指纹和重复识别。第二条仅供已配置宿主和 UI 专长的本地环境使用，默认不指定 `--source` 时检查旧快照。

```powershell
python -X utf8 -B experiments/skill-curation/check_garden.py ../skill-garden
python -X utf8 -B experiments/ui-design/validate_integration.py --source ../skill-garden/skills --config roots.json
```

## 提交内容

- 保持改动聚焦，并说明用户可见的行为变化。
- 不要提交个人技能目录、运行扫描结果、备注、来源记录、构建产物或本机配置。
- 对涉及覆盖、删除、导入、更新或建立目录联接的逻辑，说明如何避免误操作和数据丢失。
- 描述你实际运行过的验证命令及结果；没有运行时请明确说明。
