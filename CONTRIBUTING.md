# 贡献指南

Cocoa 是面向 AI 协作开发的项目模板，改动集中在约定、文档结构、技能、钩子与 CI。这里没有业务代码，但每一处改动同样需要可验证。

## 可以贡献什么

- **模板机制**：文档体系、阶段门控、质量门禁、版本流程。
- **技能**：`project-init`、`system-design` 的流程与口径。
- **钩子与 CI**：新增自动检查，或修复误报。
- **文档与示例**：README、Wiki、初始化后的示例产物。
- **Bug 报告**：初始化失败、技能误判、钩子误报、CI 配置问题。

不接受把具体技术栈、业务代码或某家公司的内部约定固化进模板。

## 修改模板时

1. 保持模板处于未初始化状态：`.template-version`、占位符、模板横幅、设计骨架都不能被填掉。
2. 改动会影响 `project-init` 时，同步更新技能正文、阶段 4 验证与 `AGENTS.md` 的文档表。
3. 新增占位符、模板说明或初始化后应删除的内容，都要纳入 `check_template.py` 的检查。

## 本地检查

```bash
python .agents/hooks/check_version_annotations.py .
python .agents/hooks/check_doc_tables.py .
python .agents/hooks/test_check_version_annotations.py
python .agents/hooks/check_template.py .
git diff --check
```

全部通过再提交。`check_template.py` 会把模板复制到临时目录、模拟一次初始化，并验证初始化后的契约。

## 提交信息

中文，动词开头：

- `文档：...`
- `维护：...`
- `版本：...`
- 版本内任务：`vX.Y.Z: TaskN 描述`

## 分支与发布

- 外部贡献从 `main` 拉分支，通过 PR 合入；维护者的小改动可直接提交到 `main`。
- 发布：更新 `.template-version` → 提交 → 打 `vX.Y.Z` tag → push → 创建 GitHub Release → 合并。必须完成上一次发布后才能开始下一版本的改动。
- Release 正文手写，汇总上个版本以来的模板变化；`CHANGELOG.md` 是给新项目用的骨架，不记录模板自身的版本。

## 不要提交

密钥、Token、真实客户数据、临时脚本与备份文件。
