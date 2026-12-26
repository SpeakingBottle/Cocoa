# .agents/hooks —— 仓库卫生钩子

这些钩子与 `e2e/` 静态契约共同把“靠记忆遵守”的约定变成机器兜底；它们都是受版本控制的治理资产，不随本机缓存忽略。

## check_version_annotations.py

检查活文档与代码注释中的**版本演进标注**，例如 `vX.Y.Z：xxx`、`（vX.Y.Z）`、`本版新增：xxx`、`Added in vX.Y.Z`。活文档只写当前口径；版本演进只留在 `doc/history-version/`、实现指南与 `CHANGELOG.md`。

- 扫描范围：Markdown/CSV 等文档整行，代码只扫注释段，避免把字符串里的版本号当演进标注。
- 豁免：`doc/history-version/`、`CHANGELOG.md`、`.agents/skills/`、`.agents/hooks/`（规范文本和钩子自身）、进行中的 `doc/vX.Y.Z-implementation-guide.md` 与 `doc/vX.Y.Z-test-report.md`（过程记录，可含提交命令与验证演进；归档后位置在 `history-version`），以及依赖目录与构建产物。
- 用法：`python .agents/hooks/check_version_annotations.py .`；本机 PostToolUse 可用 `--hook` 从 stdin 读取工具 JSON，只检查本次写入片段。
- 自测：`python .agents/hooks/test_check_version_annotations.py`。CI 的 `repo-gate` 同时跑全仓检查与自测。

本机注册示例（可选，仅本机生效）：在 `.claude/settings.json` 给 `Write|Edit` 挂 PostToolUse，命令指向本仓 `python .agents/hooks/check_version_annotations.py --hook`。`.claude/` 不提交，团队与其他编辑器由 CI 兜底。

## check_doc_tables.py

校验 `doc/system-design/*.csv` 每行列数与表头一致；空行忽略，带引号的逗号交给 `csv` 模块。表头存在空列名也失败。

```bash
python .agents/hooks/check_doc_tables.py .
```

## check_template.py —— 慕斯模板专用自测

只对未初始化的慕斯模板运行；缺少 `.template-version` 与模板清单的已初始化项目自动跳过。

检查四部分：

1. **模板源状态**：`.template-version` 是语义化版本且与后端父 POM、前端包、设置、用户更新日志一致；`project-init` 与 `system-design`、`local-dev-runbook`、`leader-code-review`、开发文档/E2E 资产及部署目标示例齐全；不存在 `tech-debt.md` 或额外索引；LICENSE 仍为模板作者；README 仍介绍后台领域模板与初始化入口；`.gitignore` 不得忽略整个 `.agents/`。
2. **参考初始化（品牌阶段）**：复制到临时目录，先验证 `1.0`、`1.0.0`、`v1.0.0` 等常见写法会规范化为三段式，再断言缺少 `--version` 或传入无法识别为版本的输入会被拒绝且不写入；随后用 `project-init/scripts/init_project.py --version v1.4`（规范化为 `1.4.0`，故意不同于模板版本）把模板初始化为测试品牌“杏子 / Apricot / apricot / 2030 Example Maintainer”，断言品牌、包名、页脚、LICENSE、SQL（改名为 `apricot_v<项目起始版本>.sql`）/加载器/空态/登录背景路径全部替换，部署目标示例随 slug 更新；旧品牌不残留；Maven/npm/锁文件/设置/用户说明/运行配置/Compose 版本均改为项目起始版本，模板 `.template-version` 与实际模板版本只留在溯源中；操作指南在品牌阶段仍完整保留；CHANGELOG 重置并分别记录模板版本与项目起点；模板版本文件移除并写入 schema 2 收尾状态；初始化后版本标注与 CSV 钩子仍通过；再次运行初始化器必须拒绝覆盖。
3. **参考收尾（项目化阶段）**：用 `project-init/scripts/finalize_project.py` 为上述测试项目传入定位、登录品牌语、日期与一套保留文档地址 `server` 访谈答案；断言操作指南页面、顶栏入口、`/guide` 路由与通用章节保留，仅 `guide/demo.ts` 与示例工单引用被移除且章号顺延，文档与用户更新说明按项目起始版本生成。先断言不加 `--apply` 的预检不写 README、状态或本机目标档案，再断言共享 README、AGENTS、开发/测试/部署/回归/上线/重建文档与 Issue/PR 模板由根文档原地派生（无残留 `init:` 区块标记，定位、部署与 `main` 分支等按访谈替换；`AGENTS.md` 是工作流唯一真源，阶段顺序、部署与发布边界及本地/远端版本分支清理规则正确；README 只保留导航摘要，部署手册等只引用真源不复制步骤），releaseNotes 与实现/测试骨架按模板生成，且不再生成 CONTRIBUTING、独立索引或债务文件；本机 `deploy/target.local.env` 只含传入的非敏感字段并被忽略，仓库示例仍为占位；登录页与首页文案、package 描述已更新；正式设计目录为待办骨架、示例原始设计归档到 `doc/examples/demo-ticket/`；`project-init`、`check_template.py`、模板 Issue 外链配置、状态文件与 CI 模板任务被清理；模板自身归档不继承（仅保留空目录）；整篇共享文档模板不得回归 assets，除 CHANGELOG 溯源外无旧品牌或模板机制引用；收尾后的钩子与四项 Python 静态契约通过；再次收尾被拒绝。
4. **生成物构建冒烟（`--with-build`）**：对收尾后的临时项目真实执行 `mvn -B -ntp package`（含测试）、`npm ci`、`npm run lint`、`npm run typecheck`、`npm run build:prod`，并断言可运行 jar 与 `dist/index.html` 产出。只有前置自测全部通过才执行。该步骤需本机有 Maven、JDK、Node 与 npm，耗时与安装依赖时间同量级，因此本地默认关闭，CI `template-selftest` 始终带参数运行。

```bash
python .agents/hooks/check_template.py .                  # 模板源 + 两阶段初始化（秒级）
python .agents/hooks/check_template.py . --with-build     # 追加收尾生成物的真实构建链（较慢）
```

CI 的 `template-selftest` job 以 `--with-build` 运行它；新项目由 `project-init/scripts/finalize_project.py --apply` 完成收尾时删除该钩子与技能自身，并同步清理本节与 CI job，不再保留模板自测。
