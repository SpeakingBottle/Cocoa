---
name: project-init
description: "Use when creating a new project from the Mousse admin template — 从慕斯模板新建项目 / 初始化后台项目 / 更换默认品牌并生成项目专属文档 / 收尾清理模板入口 / 确定新项目交付面。只用于首次初始化，不用于慕斯模板或已完成收尾项目的版本开发。"
---

# Project Init —— 从慕斯模板派生新后台项目

慕斯是可直接运行的后台管理领域模板。派生新项目时，本技能用两个受版本控制的脚本完成初始化：

1. `init_project.py`：机械、可复核地更换品牌、版权、年份、路径并重置 CHANGELOG；写入一次性收尾状态。
2. `finalize_project.py`：按访谈得到的项目定位生成项目专属说明、用户更新说明与设计待办；清理示例模块（前后端、SQL、本地场景与类型出口，含示例角色与示例人员）、操作指南（独立页、顶栏入口与路由）与一切模板入口/模板专用 CI；过滤生成基线，只保留超级管理员 `B0001`、`admin` 角色与根部门并把默认工号序列归位到 `B0002`；首页保留并随品牌改名；写入前做完整残留预检。

两个脚本都支持预检，只有 `--apply` 才写入。模板自身继续以慕斯迭代，不在自身运行本技能。

## 边界

- **做**：访谈项目身份与保留范围；替换默认品牌和用户可见文案；生成 README/AGENTS/用户更新说明/Issue 与 PR 模板/实现与测试骨架；归档示例设计、建立正式设计待办；验证并清理模板入口。
- **不做**：改技术栈、生成真实业务需求与数据字典内容、重写业务模块、修改若依原生包名或模板自身；不伪造原创品牌美术。示例模块固定清理，不提供保留选项。
- **不替用户决定**：新项目名称、定位、版权人；不编造需求、测试结果或用户确认。

## 阶段 0：探测

只读检查仓库身份：

1. 根目录是否同时存在 `.template-version`、`.template-manifest.json` 与 `.agents/skills/project-init/`？只有此时是未初始化的慕斯模板副本，可继续。
2. 若模板版本文件与项目状态都不存在而 README 已是独立项目（例如 `doc/examples/demo-ticket/` 已存在）：已完成收尾，停止，不重复改品牌。
3. 若 `.template-version` 已移除但 `.agents/skills/project-init/.init-state.json` 仍在：品牌阶段已完成、等待收尾。读取状态确认项目身份，从阶段 1 的定位/品牌语问题继续，不重新初始化。
4. 仅残留其中一项或文件损坏：报告缺项并请用户确认恢复还是继续，不机械覆盖。读取 `.template-manifest.json` 的默认值：中文名、英文名、slug、版权人、年份。

## 阶段 1：访谈

一次问一批，得到答案先复述。

### 第一批：项目身份与定位

- 中文名、英文显示名（帕斯卡英文标识，如 `Apricot`）、小写 slug（如 `apricot`，用于包名、容器名、库名、Redis 键前缀）。
- 版权年份与版权人。模板作者 `SpeakingBottle` 不应原样保留为新项目版权人。
- **一句话定位**（`--summary`，2–160 字）：面向谁、解决什么、是什么形态的后台，例如“面向社区运营团队的活动筹备与协作后台”。它会进入 README、AGENTS ①、releaseNotes、package 描述与初始化文档。
- **登录品牌语**（`--tagline`，可选）：一句面向使用者的短语，例如“让每一次活动，都有清晰的流程与记录”；省略时复用定位。
- 初始版本日期（`--release-date`，默认当天），用于用户更新说明与测试报告骨架。
- 项目形态默认沿用若依前后端分离的后台管理 Web 应用；若团队要改变形态，另开设计，不在初始化中改技术栈。

### 第二批：保留范围与后续资产

- 示例模块与操作指南固定由收尾器清理：`ruoyi-demo` 前后端、父 POM 模块与依赖管理登记、启动模块 `ruoyi-admin/pom.xml` 的示例依赖、示例增量 SQL、`e2e/demo_ticket_lifecycle.py` 与 `e2e/native_baseline_lifecycle.py` 本地场景全部移除，原四份设计归档到 `doc/examples/demo-ticket/` 仅作历史参考；`finalize_project.py` 的 `sanitize_baseline_sql` 还会过滤 `backend/sql/ry_20260417.sql` 的种子：删除除 `user_id=1/B0001` 外的示例用户、除 `role_id=1/admin` 外的普通及示例角色、除 `dept_id=100` 外的示例部门及非管理员绑定/授权；基线没有额外种子时保持原文，注入示例行时会被清除，序列归位到 `next_value=2`。这是对生成项目脚本的清理，不连接或修改任何已存在的数据库实例；操作指南页面、顶栏入口与 `/guide` 路由一并移除。**首页保留**（精简欢迎块与可配置快捷入口），品牌名与标题随初始化自动替换。
- 新项目是否保留中文单语？模板现有文档为中文；如需英文 README 另行新增，不机械翻译归档。
- 原创品牌资产的安排：由团队提供 Logo、favicon、装饰徽记、皮肤/登录背景、加载与空态素材的时间与责任人；收尾前没有原创素材时如实登记为占位待办。

访谈后复述“新项目是什么、默认品牌换什么、生成哪些文档、示例模块与操作指南清理后交付面是什么、下一步做什么”，请用户确认。

## 阶段 2：初始化方案

输出清单等待确认。两阶段脚本的职责边界如下：

| 对象 | 动作 | 说明 |
|---|---|---|
| 产品源码、配置、前端文案、部署名、保留的技能/钩子说明 | `init_project.py` | 慕斯→中文名；Mousse→英文名；MOUSSE→大写；mousse→slug；替换版权人与年份；CHANGELOG 除外 |
| 品牌文件/路径 | 同上 | 含 `Mousse*` 组件目录、`mousseLoading.ts`、`login-mousse.svg`、`mousse_v0.1.0.sql` 及全部引用 |
| `CHANGELOG.md` | 同上重置，收尾时追加 | 新项目 `[未发布]` 初始条目，保留“基于慕斯模板初始化”的溯源；不继承慕斯自身版本日志 |
| `.template-version`、`.template-manifest.json` | `init_project.py --apply` 移除，`.init-state.json` 供收尾 | 状态只含项目身份与模板版本，随 `project-init` 目录在收尾时删除 |
| `README.md`、`AGENTS.md` | `finalize_project.py` 生成项目专属初稿 | 填入定位、技术栈、启动命令、治理与人工复核；不是只改品牌名 |
| 首页与 `package.json` description | `finalize_project.py` 复核并改写 | 首页保留：欢迎块标题随品牌名替换、快捷入口默认项按当前账号真实可见菜单过滤；`package.json` description 使用访谈定位 |
| `frontend/src/config/releaseNotes.ts` | `finalize_project.py` 生成初稿 | 只描述初始化阶段已具备的能力，不声称已有原创品牌或正式业务 |
| `.github/PULL_REQUEST_TEMPLATE.md`、Issue 表单、`config.yml` | 前两者生成项目版，`config.yml` 模板外链删除 | 不再指向模板作者或模板仓库 |
| `e2e/README.md`、`doc/system-develop/*` | 生成/改写为项目口径 | 移除模板自测、模板源状态与一次性工具入口；保留测试、部署、回归、技术债基线 |
| `doc/v0.1.0-implementation-guide.md`、`doc/v0.1.0-test-report.md`（版本取自状态） | 覆盖为项目初始化骨架；`doc/history-version/` 清理为空目录 | 状态写明进行中/待实测，人工复核待用户确认；不继承模板交付历史或模板自身归档 |
| `doc/system-design/*` | 原四份移入 `doc/examples/demo-ticket/` 并加用途说明；正式目录生成待办骨架 | 两份 CSV 只有表头；README、页面与流程写清要确认的问题，不编造需求 |
| `frontend/src/assets/logo/*.svg`、`public/favicon.svg`、皮肤/登录背景、加载/空态 SVG | 不由脚本替换 | 机械改名不等于视觉换新；README「初始化待办」、AGENTS、实现指南与技术债登记为占位，待团队原创设计 |
| `.agents/skills/project-init/`、`.agents/hooks/check_template.py`、`.agents/hooks/README.md` 模板自测节、`.github/workflows/ci.yml` 的模板任务与旧入口检查 | `finalize_project.py --apply` 清理 | 一次性初始化资产不留在新项目；保留的技能、钩子、主体 CI 与文档钩子继续工作 |
| 示例模块（`backend/ruoyi-demo`、`frontend/src/views/demo`、`api/demo`、`types/api/demo`、父 POM 模块/依赖管理与启动模块示例依赖、示例增量 SQL、`e2e/demo_ticket_lifecycle.py`、`e2e/native_baseline_lifecycle.py`、`e2e/run.py` 本地场景登记） | `finalize_project.py --apply` 清理 | 后端单测与依赖随之移除；`sql_contract.py`、`permission_contract.py` 在无示例模块时只核对基线卫生；`doc/examples/demo-ticket/` 保留历史设计参考 |
| 操作指南（`frontend/src/views/guide`、顶栏入口、`/guide` 路由）与模板首页 | 指南清理、首页保留 | 派生的新项目按自己的业务另建帮助页面；首页欢迎块与快捷入口继续可用，`utils/shortcut.ts` 保留 |

技术内部命名不要求更换：若依 Maven 子模块名与 `com.ruoyi` 基础包、设计令牌 `--ms-` / 类前缀 `ms-`、替换后的新品牌组件名可继续沿用。它们不是用户可见的默认文案。

## 阶段 3：执行

先完成访谈并确认。建议在独立副本/派生仓库中操作，且先完成两阶段脚本再手工定制生成文件，避免收尾锚点被提前改写。

1. **品牌阶段预检**（不加 `--apply` 不写入）：

   ```bash
   python .agents/skills/project-init/scripts/init_project.py --root . \
     --zh-name "杏子" --en-name Apricot --slug apricot --author "杏子项目组" --year 2026
   ```

2. 核对输出中的替换次数、组件目录、加载器、登录背景与 SQL 文件改名清单；确认后追加 `--apply`。脚本拒绝已初始化项目、非法标识或已存在目标路径，并在 `.agents/skills/project-init/.init-state.json` 记录状态。

3. **收尾阶段预检**（替换为访谈确认的定位、品牌语与日期）：

   ```bash
   python .agents/skills/project-init/scripts/finalize_project.py --root . \
     --summary "面向社区运营团队的活动筹备与协作后台" \
     --tagline "让每一次活动，都有清晰的流程与记录" \
     --release-date 2026-12-25
   ```

   预检会构建完整内存计划、校验全部改写锚点并扫描生成后的品牌/模板机制残留；任何缺项或残留都会以非零退出，不写入文件。确认摘要后追加 `--apply`，脚本才执行归档移动、生成/更新、删除模板入口与状态。

4. 逐项审阅生成结果：README/AGENTS 的定位是否符合项目真实情况，用户更新说明是否只描述已具备能力，正式设计四件套确实还是待办，示例参考目录带说明。需要调整就在生成稿基础上改；不要回头重新运行已删除的初始化脚本。

5. 审阅 `deploy/` 与 `frontend/src/router/index.ts`：确认示例模块 SQL 挂载、Dockerfile 示例模块复制、类型出口与 `/guide` 路由已清理；`backend/ruoyi-admin` 等原生模块保持原样，团队业务按 `system-design` 另立 Task。

6. 确认 `.gitignore` 仍只忽略缓存与构建物，`.agents/skills/` 和 `.agents/hooks/` 的规则继续受版本控制；`.init-state.json` 已随技能目录移除。

## 阶段 4：验证

```bash
# 除 CHANGELOG 的初始化溯源外，旧品牌应无残留；project-init/check_template 等模板机制名不应再出现
grep -R -n -I -E 'project-init|check_template|template-selftest|\.template-|init_project|finalize_project|慕斯|Mousse|MOUSSE|mousse|SpeakingBottle' \
  --exclude-dir=node_modules --exclude-dir=target --exclude-dir=dist --exclude-dir=.git --exclude-dir=__pycache__ \
  --exclude=CHANGELOG.md --exclude=package-lock.json .

python -B .agents/hooks/check_version_annotations.py .
python -B .agents/hooks/check_doc_tables.py .
python -B .agents/hooks/test_check_version_annotations.py
python e2e/run.py static -v          # 先在 frontend 安装依赖以运行 SFC 点检
git diff --check
```

- [ ] 收尾预检与 `--apply` 均成功；`.template-version`、模板清单、`project-init`、`check_template.py`、模板 Issue 配置与 `.init-state.json` 已移除；CI 四项主体任务仍在且不再引用模板入口。
- [ ] `LICENSE`、页脚、README、AGENTS ①、releaseNotes 与 package 描述符合新项目定位与版权；用户文案只描述真实已具备能力。
- [ ] `doc/system-design/` 为待团队填写的骨架，`doc/examples/demo-ticket/` 明确为已移除示例工单的历史参考；实现指南/测试报告明确“待实测/待用户确认”，没有把自动生成写成验收通过。
- [ ] README「初始化待办」列明原创品牌资产仍为占位及责任人安排；品牌美术替换前不宣称完成视觉设计。
- [ ] 后端单测与打包、前端 lint/typecheck/build、`e2e/run.py static` 5 项、Python 静态契约与文档钩子通过；真库/浏览器/容器按回归清单实测后写入报告。示例模块与操作指南已清理、首页保留并在新品牌下可渲染。
- [ ] `git status` 只有预期改动，没有 `.env`、私钥、本机临时脚本或模板缓存；提交前由维护者审阅生成文案。

## 阶段 5：交接

1. 汇报新项目定位、两阶段脚本实际改动、验证结果、仍为占位的品牌美术与 README 待办。
2. 中文提交：`初始化：<项目名> 项目骨架`。不 push、不建 Release，除非用户明确授权。
3. 下一步使用 `system-design` 为真实需求产出四件套与实现指南；后续开发按 `AGENTS.md` 的七步工作流与人工复核门禁执行。

## 红线

- 不在慕斯模板源仓库运行初始化或收尾；不覆盖已初始化/已收尾项目，不手改 `.template-*` 绕过两阶段校验。
- 不把脚本自动改写的文案与加载图形声称为原创品牌设计；不继承模板版权人与许可作者。
- 不编造需求、业务数据、测试结果或用户确认；`--summary/--tagline` 必须来自访谈或用户确认。
- 初始化后不得保留可再次删除模板自身、误改其他项目或重新生成模板入口的脚本。
