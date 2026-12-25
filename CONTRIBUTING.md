# 贡献指南

慕斯是 Cocoa 项目治理在后台管理方向的领域模板：本身是可直接运行、可迭代的 Vue 3 + Spring Boot 后台，同时是派生新后台项目的起点。欢迎贡献后台通用能力、原创设计系统、工程治理与文档；不接受任何具体企业内部业务、私有约定或真实数据。

## 可以贡献什么

- **模板与治理机制**：文档体系、阶段门控、Task 闭环、技能、钩子、CI、静态契约与本地 E2E。
- **后台通用能力**：原生若依通用页面修复、示例工单权限/状态机参考实现、通用组件、主题与无障碍、部署可用性。
- **原创设计**：五皮肤与亮暗资产、加载/空态/登录视觉、响应式与减少动效，须保持可编辑矢量、无外链。
- **文档与缺陷**：README、开发文档、回归清单、技术债、可复现 bug 报告及对应回归断言。

不接受：企业内部敏感数据、真实凭证或客户资料、与后台领域模板无关的私有流程、把内部工作稿或本机缓存提交进仓库。产品范围以 README 与系统设计为准。

## 修改模板时

1. 保持模板源状态：`.template-version` 与产品版本一致，`.template-manifest.json` 的默认值、初始化器/收尾器入口与 `project-init/assets/` 模板资产有效，`project-init`、`check_template.py` 和测试资产完整，README 仍说明领域模板与两阶段派生方式。
2. `project-init/scripts/init_project.py` 的品牌替换、路径改名、CHANGELOG 重置与状态记录，以及 `project-init/scripts/finalize_project.py` 的项目文档生成、文案改写、模板入口清理与残留预检；改默认文案、模板文档或 `Mousse/mousse` 命名时同步更新清单、收尾资产、自测断言与技能。
3. `.agents/skills` 与 `.agents/hooks` 是治理资产必须受版本控制；`.gitignore` 只忽略 `__pycache__` 等缓存，不忽略整个 `.agents/`。
4. 改表结构同步数据字典、幂等 SQL、部署挂载与 `sql_contract.py`；改权限同步 Controller 注解、菜单 SQL、权限矩阵、前端并改 `permission_contract.py`；改版本源同步 `version_contract.py` 与 CI。
5. 文档遵循 `AGENTS.md`：活文档只写当前口径，版本演进只进实现指南、ARCHIVE 与中文 CHANGELOG；临时评审报告用完即删。

## 本地检查

```bash
# 文档与模板钩子（Python 3）
python .agents/hooks/check_version_annotations.py .
python .agents/hooks/check_doc_tables.py .
python .agents/hooks/test_check_version_annotations.py
python .agents/hooks/check_template.py .

# 后端单测（JDK 17+、Maven）
cd backend && mvn -B -ntp test && mvn -B -ntp -DskipTests package

# 前端门禁（Node 22）
cd frontend && npm ci && npm run lint && npm run typecheck && npm run build:prod
cd .. && python e2e/run.py static
```

全部通过、`git diff --check` 干净再提交；未跑项如实写原因。新增能力先读 `doc/system-develop/project-development.md` 与 `testing-strategy.md`，按 Task 小步提交并记录验证。

## 提交与分支

- 中文提交，动词或类型开头，如 `修复：...`、`文档：...`、`维护：...`；版本内任务用 `vX.Y.Z: TaskN 摘要`。
- 本仓库 `main` 是 Cocoa 主分支，`admin-penal` 是独立领域模板分支，无共同历史；不要向 `main` 合并或重写它。派生新项目由用户另行复制/派生后运行 `project-init`，不在模板源仓库运行初始化。
- 推送、合并、打 tag、Release、修改默认分支或仓库设置由维护者明确授权后手动执行；CI 绿与用户验收是发布前提。

## 不要提交

真实密钥、口令、Token、客户数据、生产配置、`.env`、私钥、日志、上传、构建产物、本机智能体缓存（`.claude/`、`__pycache__`、`.playwright-mcp/` 等）、私有工作稿与备份。

许可见 [LICENSE](LICENSE)，上游与依赖归属见 README。
