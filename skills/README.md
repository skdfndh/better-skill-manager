# 兼容快照

这里保留[迁移前版本](https://github.com/skdfndh/better-skill-manager/tree/0e242e571eaf3801df2ee07979c4a47e8cd04578/skills)的目录、脚本和依赖清单，供旧路径及历史回归使用。新的公开技能和修订提交到 [Skill Garden](https://github.com/skdfndh/skill-garden)。新安装请查看[已验证版本](https://github.com/skdfndh/skill-garden/tree/abddf0f72ff62bf0bacff753ce395bf9d22c38a2/skills)和[迁移说明](https://github.com/skdfndh/skill-garden/tree/abddf0f72ff62bf0bacff753ce395bf9d22c38a2/docs/migration.md)。

下表七个名称在新仓库中继续使用。`f-d-u-d` 仅保留在此快照中。已有安装可以继续运行，无须重建联接。

| 入口 | 用途 | 专长安排 |
|---|---|---|
| [ui-design](ui-design/SKILL.md) | UI、体验审查与动效 | 设计、平台和动效按任务加载 |
| [document-workflow](document-workflow/SKILL.md) | PDF、OCR、演示稿、网页与图解 | 按文件类型与输出选择制作链路 |
| [development-workflow](development-workflow/SKILL.md) | 规划、规格实施、调试与测试 | 已内置最小调试流程，OpenSpec 按阶段选择 |
| [writing-workflow](writing-workflow/SKILL.md) | 中文 LaTeX 论文正文及中英文表达润色 | LaTeX 正文离线润色和通用语言润色分别选择专长 |
| [skill-curator](skill-curator/SKILL.md) | 评价与专长整合 | 区分静态判断、路由推演与实际任务验证 |
| [emil-frontend](emil-frontend/SKILL.md) | 旧名称兼容 | 单向交给 ui-design |
| [conversation-handoff](conversation-handoff/SKILL.md) | 长对话交接与续接提示词 | 核对任务状态、授权、资料与下一步 |

[f-d-u-d](f-d-u-d/SKILL.md) 保留为历史入口。新安装可以直接选择对应的查找、创建、安全检查或整理技能。

## 旧版安装与依赖

将所选文件夹导入自己的技能库，再通过管理工具接入各 Agent。总入口和专长应能按目录中标注的相邻路径找到；同名内容不同时先预览差异，不覆盖现有改造。

专长目录内的相对链接面向安装后的技能库。仓库未附带的专长，在 GitHub 页面中可能没有对应目标；它们是外部运行依赖，不是遗漏的打包文件。入口与专长的对应关系见 [runtime-dependencies.json](runtime-dependencies.json)。已有 UI 专长关系见其 [目录](ui-design/references/specialists.md)。

外部技能的来源、许可证、资源完整性与实际兼容性应分别检查；仓库的 MIT 许可证不改变外部技能的许可。缺少专长时报告缺口，不把目录存在当作可以运行，也不自动安装全部依赖。

## OCR 的本地修复

文档入口要求本地 OCR 失败时停止。外部 OCR 包可能仍有自动切云端行为。使用相关路径前检查初始化逻辑；必要时按 [补丁说明](../patches/README.md) 应用局部修复，或停止该路径，不凭总入口文字推定外部脚本已经安全。

这些入口不随应用启动自动安装，也不自动删除现有独立技能。整理过程与验证范围见 [整理记录](../docs/skill-curation-and-cleanup.md)。
