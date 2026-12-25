---
name: project-init
description: "Use when creating a new project from the Mousse admin template — 从慕斯模板新建项目 / 初始化后台项目 / 更换模板默认品牌文案 / 清除模板残留 / 确定新项目交付面。只用于首次初始化，不用于慕斯模板或已初始化项目的版本开发。"
---

# Project Init —— 从慕斯模板派生新后台项目

慕斯是可直接运行的后台管理领域模板。派生新项目时，本技能把默认的慕斯品牌、版权、示例文案与模板专属文件换成本项目自己的身份，并让新项目保留相同的工程治理。模板自身继续以慕斯迭代，不在自身运行本技能。

## 边界

- **做**：访谈项目身份与保留范围；替换默认品牌和用户可见文案；重置项目日志与 README/AGENTS 的项目理解；确认示例工单去留；初始化后自检并清理模板专属文件。
- **不做**：改技术栈、重写业务模块、生成需求设计、修改若依原生包名或模板自身。详细需求交给 `system-design` 与后续 Task。
- **不替用户决定**：新项目名称、版权人、是否保留示例工单都要问；不编造需求。

## 阶段 0：探测

只读检查仓库身份：

1. 根目录是否同时存在 `.template-version`、`.template-manifest.json` 与 `.agents/skills/project-init/`？只有此时是未初始化的慕斯模板副本，可继续。
2. 若两者都不存在而 README 已有独立项目身份：已初始化，停止，不重复改品牌。
3. 仅残留其中一项：报告缺项并请用户确认恢复还是继续，不机械覆盖。
4. 读取 `.template-manifest.json` 的默认值：中文名、英文名、slug、版权人、年份。

## 阶段 1：访谈

一次问一批，得到答案先复述。

### 第一批：项目身份

- 中文名、英文显示名（帕斯卡英文标识，如 `Apricot`）、小写 slug（如 `apricot`，用于包名、容器名、库名、Redis 键前缀）。
- 一句话定位、目标用户、项目形态（默认沿用若依前后端分离的后台管理 Web 应用）。
- 版权年份与版权人。模板作者 `SpeakingBottle` 不应原样保留为新项目版权人。

### 第二批：范围

- 是否保留示例工单作为团队的业务分层范本？保留则只把“慕斯”品牌文案换掉，工单业务、角色键 `demo_*`、表名 `demo_ticket*` 与示例菜单保持；删除则须另立 Task 清理前后端、SQL、菜单与文档，不能只删页面。
- 新项目是否保留中文单语？模板现有文档为中文；如需英文 README 另行新增，不机械翻译归档。
- 当前是否保留若依原生用户、角色、菜单、部门、字典、公告与监控能力？默认为是。

访谈后复述“新项目是什么、默认品牌换什么、示例是否保留、下一步做什么”，请用户确认。

## 阶段 2：初始化方案

输出清单等待确认。品牌初始化器负责机械替换与改名，其余由本技能按访谈处理：

| 对象 | 动作 | 说明 |
|---|---|---|
| 产品源码、配置、前端文案、部署名 | 运行 `init_project.py` | 慕斯→中文名；Mousse→英文名；MOUSSE→大写；mousse→slug；替换版权人与年份 |
| 品牌文件/路径 | 同上 | 含 `Mousse*` 组件目录、`mousseLoading.ts`、`login-mousse.svg`、`mousse_v0.1.0.sql` 及引用 |
| `CHANGELOG.md` | 重置 | 写新项目 `[未发布]` 初始条目，保留“基于慕斯模板初始化”的溯源；不继承慕斯自身版本日志 |
| `.template-version`、`.template-manifest.json` | 删除 | 初始化后不再是模板源 |
| `README.md` | 人工重写 | 去掉模板说明，写新项目定位、快速开始、模块与部署；不得只改品牌名就交付 |
| `AGENTS.md` | 人工改写 ① 项目理解 | 填新项目定位、核心对象、交付面；治理章节与工作流保留 |
| `LICENSE` | 自动替换后核对 | 保持 MIT，版权人与年份为新项目；不保留 SpeakingBottle |
| `frontend/src/assets/logo/*.svg`、`public/favicon.svg`、登录/空态/皮肤 SVG | 项目提供原创资产后替换 | 机械改名不等于视觉换新；无品牌资产时明确告知仍为模板占位美术，后续替换 |
| `frontend/src/config/releaseNotes.ts` | 人工改写用户说明 | 去除对慕斯品牌历史的叙述，写新项目首个版本功能 |
| `doc/system-design/*`、进行中的指南/报告 | 按新项目重做或保留为示例说明 | 不把示例工单设计误称为新项目全部需求 |
| `doc/history-version/` | 清空后保留目录骨架 | 不继承模板的版本归档；新项目从自己的版本开始 |
| `CONTRIBUTING.md`、`.github/ISSUE_TEMPLATE/` | 改写或删除 | 模板仓库的贡献入口不直接当作新项目社区规则 |
| `.agents/skills/project-init/`、`.agents/hooks/check_template.py` | 验证后删除 | 初始化后不应继续提供模板初始化入口 |

技术内部命名不要求更换：若依 Maven 子模块名与 `com.ruoyi` 基础包、设计令牌 `--ms-` / 类前缀 `ms-`、`Mousse*` 被替换后的新品牌组件名可继续沿用。它们不是用户可见的默认文案。

## 阶段 3：执行

1. 用户确认后，先运行预检：

   ```bash
   python .agents/skills/project-init/scripts/init_project.py --root . --zh-name "新中文名" --en-name NewName --slug newname --author "版权人" --year 2026
   ```

2. 核对输出中替换次数、组件目录、加载器、登录背景和 SQL 文件改名清单；确认后追加 `--apply`。脚本会拒绝已初始化项目、非法标识或已存在的目标路径。
3. 按阶段 2 重写 README、AGENTS ①、releaseNotes 与必要设计文档。品牌资产须由用户提供或后续设计；不得声称自动改名已经产生新 Logo。
4. 若用户选择移除示例工单，另开 Task：删 `backend/ruoyi-demo`、父 POM 登记、`frontend/src/views/demo` 与 API/类型、`mousse_v0.1.0.sql` 中示例表/字典/角色/菜单、对应测试与文档；原生能力保留。
5. 检查 `.gitignore` 仍只忽略缓存与构建物，`.agents/skills/` 和 `.agents/hooks/` 的规则继续受版本控制。

## 阶段 4：验证

```bash
# 除 CHANGELOG 的模板溯源与待删除的 project-init 自身外，旧品牌应无残留
grep -R -n -E '慕斯|Mousse|MOUSSE|mousse|SpeakingBottle' \
  AGENTS.md README.md LICENSE frontend/src frontend/index.html frontend/package.json backend deploy doc .github 2>/dev/null

python .agents/hooks/check_version_annotations.py .
python .agents/hooks/check_doc_tables.py .
git diff --check
```

- [ ] `.template-version` 与 `.template-manifest.json` 已移除，旧品牌/旧路径清零。
- [ ] `LICENSE`、页脚与文档版权属于新项目，新项目提供或计划替换品牌美术。
- [ ] `README.md` 已是新项目说明，`AGENTS.md` ① 已按访谈更新，`system-design` 四份产物已确认取舍。
- [ ] 保留示例工单时，后端单测、前端 lint/typecheck/build 与静态契约仍通过；删除时另开 Task 并同步全部引用。
- [ ] `git status` 只有预期改动，没有 `.env`、私钥、模板缓存或本机路径。

## 阶段 5：交接与自删除

1. 汇报新项目定位、替换范围、仍为占位的品牌美术与待办。
2. 经用户确认初始化验证通过后，删除模板专属入口：

   ```bash
   git rm -r .agents/skills/project-init .agents/hooks/check_template.py
   ```

   如尚未纳入 git，使用 `rm -rf`/`Remove-Item -Recurse -Force` 删除同两个路径。同步清理 `.agents/hooks/README.md` 的 `check_template.py` 一节与 `CONTRIBUTING.md` 中模板自测说明。
3. 中文提交：`初始化：<项目名> 项目骨架`。不 push、不建 Release，除非用户明确授权。
4. 下一步使用 `system-design` 为真实需求出设计四件套与实现指南。

## 红线

- 不在慕斯模板源仓库运行；不覆盖已初始化项目。
- 不把脚本自动改名声称为原创品牌设计；不继承模板版权人与许可作者。
- 不编造需求、技术栈、测试结果或用户确认。
- 初始化后不得保留可再次删除模板自身或误改其他项目的入口。
