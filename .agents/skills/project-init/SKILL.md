---
name: project-init
description: "Use when a project is first created from this template and needs initialization — 初始化项目 / 第一次使用模板 / 新建项目 / 摸清项目需求 / 清理占位符 / 确定设计产物。Only for first-run setup; not for later version development."
---

# Project Init —— 第一次使用模板时的项目初始化

把模板从「通用骨架」变成「这个项目自己的骨架」：摸清项目要做什么，决定哪些设计产物适用，填掉占位符，清理用不上的模板文件，然后删除本技能。

## 定位与边界

- **本技能做**：项目级初始化——项目定位、形态、交付面、文档产物取舍、README/AGENTS/CHANGELOG/LICENSE 的初始内容。
- **本技能不做**：版本级需求分析、详细设计、实现指南、代码脚手架、技术选型。这些交给 `system-design` 和具体开发流程。
- **不要在模板仓库本身运行本技能**。它是给「从模板复制出来的新项目」用的；在模板源仓库运行会删除模板里的 `project-init`。

## 触发条件

用户说以下内容时使用：

- 「初始化项目」「开始一个新项目」「这个模板怎么用」
- 「帮我摸清楚这个项目要做什么」
- 「清理模板占位符」「确定设计文档要哪些」

不触发：已有项目的日常开发、版本迭代、代码评审、部署。

## 原则

1. **先探测再动手**：已初始化的项目不覆盖，先报告状态。
2. **先确认再执行**：所有删除、改名、合并先列成清单，用户确认后执行。
3. **不替用户做决定**：技术栈、项目形态、设计产物取舍都要问；可以给建议，但不默认。
4. **不编造需求**：不知道就写 `TODO` 或留空，不填假内容。
5. **不写代码**：本技能只改文档与配置；代码脚手架由后续开发流程负责。
6. **保持单一事实源**：改一个文件名，就同步改 `AGENTS.md`、README、测试策略里的所有引用。

---

## 阶段 0：探测

先只读，不改：

1. 读 `AGENTS.md`、`README.md`、`README_en.md`、`CHANGELOG.md`、`LICENSE`。
2. 读 `doc/system-design/` 四份模板、`doc/system-develop/` 两份文档。
3. 检查是否还有模板占位符：

   ```bash
   grep -R -n -E '\{\{[A-Z][A-Z0-9_]*\}\}' AGENTS.md README.md README_en.md CHANGELOG.md LICENSE doc .agents 2>/dev/null
   ```

4. 判断状态：
   - **未初始化**：还有 `{{...}}`，或 README 仍在介绍 Cocoa 模板，四份设计模板仍是空骨架 → 继续阶段 1。
   - **部分初始化**：部分占位符已填、部分未填 → 报告哪些已填，询问是否继续补齐。
   - **已初始化**：没有占位符，设计文档已有真实内容 → 停止，不重复执行；除非用户明确要求「重新初始化」，并逐项确认覆盖范围。

输出一句状态结论，再进入阶段 1。

## 阶段 1：访谈

分批问，不要一次抛十几个问题。每批得到答案后先复述，再问下一批。

### 第一批：项目定位

- 项目名称（中文 / 英文 / 缩写）？
- 一句话定位：解决什么问题、给谁用？
- 主要使用者与角色有哪些？
- 项目形态：Web 应用 / API 服务 / CLI 工具 / 桌面应用 / 数据管道 / 游戏 / 其他？

### 第二批：形态与边界

- 有没有 UI？如果有，是网页、桌面、移动端还是命令行界面？
- 有没有需要持久化的数据？数据大致有哪些对象？
- 有没有多角色协作或状态流转？
- 有没有对外接口、命令契约或插件契约？
- 交付形态：源码 / 安装包 / 容器 / 在线服务 / 离线交付 / 其他？
- 本版明确不做什么？

### 第三批：工程约束

- 技术栈是否已定？如果已定，是什么？如果未定，是否希望本技能只留 `TODO`？
- 测试要求：只做单测，还是需要集成 / 端到端 / 性能 / 安全？
- 文档语言：中文 / 英文 / 双语？
- 是否需要英文 README（`README_en.md`）？中文单语项目可删除，避免长期维护两份。
- 版本起点：`0.1.0` 还是 `1.0.0`？
- 版本号的单一来源放在哪里？（如 `VERSION` 文件、`package.json`、`pyproject.toml`、其他）
- 默认分支名：`main` 还是其他？
- LICENSE 的年份与版权人？

访谈结束后，用一段话复述「项目是什么、给谁用、交付什么、本版不做什么」，请用户确认。

## 阶段 2：初始化方案

输出一张表，逐项写清动作与依据，**等用户确认后才执行**。

| 文件 | 动作 | 依据 |
|---|---|---|
| `AGENTS.md` | 填 ① 项目理解；按实际产物改 ② 文档表 | 访谈结果 |
| `README.md` | 整体重写：删除模板说明横幅、仓库图标、Cocoa 项目介绍、快速开始与 Wiki 链接，填入项目名、定位、简介、快速开始命令 | 访谈结果 |
| `README_en.md` | 整体重写为英文镜像；不需要则删除 | 是否需要英文镜像 |
| `assets/icon.svg`、`assets/icon-512.png`、`assets/icon-1024.png` | 删除模板图标；用户提供品牌图标时用同名文件替换；`assets/` 为空则一并删除 | 模板品牌资源不应带入新项目 |
| `CHANGELOG.md` | 填初始版本号与日期；删除模板说明引用块 | 版本起点 |
| `.template-version` | 读取版本写入 CHANGELOG 初始条目，然后删除 | 模板版本溯源 |
| `LICENSE` | 填年份与版权人；把模板作者 `SpeakingBottle` 替换为项目版权人 | 访谈结果 |
| `doc/system-design/01-data-dictionary.csv` | 保留 / 删除 | 是否有持久化数据或结构化对象 |
| `doc/system-design/02-page-design.md` | 保留 / 改名 / 合并 / 删除 | 是否有 UI 或交互面 |
| `doc/system-design/03-business-flow.md` | 保留 / 改名 / 合并 / 删除 | 是否有多角色或状态流转 |
| `doc/system-design/04-permission-matrix.csv` | 保留 / 改名 / 合并 / 删除 | 是否有权限模型或接口契约 |
| `doc/system-develop/project-development.md` | 填已知架构、核心对象、约束；未知标 `TODO` | 访谈结果 |
| `doc/system-develop/testing-strategy.md` | 勾选适用层级；命令未知标 `TODO` | 测试要求 |
| `.gitignore` | 改写顶部说明为项目自己的；在通用基线之上按技术栈追加构建产物与依赖目录 | 技术栈 |
| `.github/workflows/ci.yml` | 填 `build-test` 的构建与测试命令；删除 `template-selftest` job；未定则保留 `TODO` 与故意失败 | 技术栈 |
| `.agents/skills/system-design/SKILL.md` | 同步阶段 0 产物表、各阶段写入路径与目录树为实际文件名；删除的产物标为不适用 | 设计产物取舍 |
| `CONTRIBUTING.md` | **删除** | 模板贡献指南不适用于新项目 |
| `.github/ISSUE_TEMPLATE/` | **删除整个目录** | 表单面向模板仓库，新项目需要时自建 |
| `.agents/hooks/check_template.py` | **删除** | 模板专用自测，新项目无 `.template-version` |
| `.agents/skills/project-init/` | **删除整个目录** | 初始化完成后不再需要 |

### 四份设计产物的取舍规则

不要预设「非 Web 就改成什么」的固定映射。逐份问用户：

- **01 数据字典**：有持久化数据、结构化配置、消息契约或核心对象清单 → 保留；完全没有结构化数据 → 可删除。
- **02 页面设计**：有 UI（网页 / 桌面 / 移动 / GUI）→ 保留；只有命令行或纯后台 → 可改名为「交互设计」或「命令设计」；没有交互面 → 删除或并入 03。
- **03 业务流程**：多角色协作、状态流转、审批链 → 保留「业务流程」；单角色、无状态 → 可改名为「功能设计」，写输入、处理、输出、异常；两者都有 → 以一个为主文件，另一个作为章节，不另起第二份。
- **04 权限矩阵**：有角色与数据范围 → 保留「权限矩阵」；只有 API / CLI / 库契约 → 可改名为「接口清单」；两者都有 → 以一个为主，另一个作为附录文件。

所有改名、合并、删除都要在方案表里写清，并同步更新 `AGENTS.md` ②、README、`testing-strategy.md` 中的引用。

## 阶段 3：执行

按已确认的方案改文件：

1. 替换所有 `{{...}}` 占位符；确实未知的值写成 `TODO:`，不保留 `{{...}}`（否则阶段 4 的占位符检查会失败）。删除 `project-init` 注释。注意：`.github/workflows/` 里的 `${{ ... }}` 是 GitHub Actions 表达式，不是模板占位符，不要替换；`.agents/hooks/check_template.py` 里的 `{{...}}` 是自测脚本的字面量，该文件随后会删除，不要改。
2. 填写 `AGENTS.md` ①，控制在 5–10 行，不写成需求文档。
3. 更新 `AGENTS.md` ② 的文档表：只列实际存在的产物；删除的不要留。
4. 重写 README / README_en：删除顶部的模板说明横幅（以 `> **模板仓库**` / `> **Template repository**` 开头的块）、仓库图标、Cocoa 项目介绍、模板自带的快速开始、Cocoa Wiki 链接行，替换为项目的项目名、定位、简介、快速开始命令与文档表。改写后 README 中不得再出现 Cocoa 模板相关内容。若用户不要英文镜像，删除 `README_en.md`，并从 README 的目录树移除对应引用。
5. 填 `CHANGELOG.md` 的初始版本与日期，并删除顶部的模板说明（以 `> 本文件是从 Cocoa 模板创建` 开头的引用块）。把 `LICENSE` 的版权行 `Copyright (c) <年份> <版权人>` 改为项目的年份与版权人；模板作者 `SpeakingBottle` 必须替换掉，不得保留。如果版本号单一来源是尚不存在的文件（如 `VERSION`），创建它并写入初始版本号。如果根目录存在 `.template-version`，读取其中的版本号，在初始版本条目下补一行「基于 [Cocoa](https://github.com/SpeakingBottle/Cocoa) v<版本号> 初始化。」，然后删除 `.template-version`。
6. 按方案处理四份设计模板：
   - 保留的：删掉顶部「本文件是默认模板」说明，换成项目口径；
   - 改名的：同步改所有引用；
   - 合并的：保留一个主文件，删除另一个；
   - 删除的：从文档表与 README 中移除引用。
7. 填 `project-development.md` 与 `testing-strategy.md` 的已知部分；未知处统一写 `TODO:`，不要编造。`testing-strategy.md` 里的 `{{..._COMMAND}}` 占位符必须替换为实际命令或 `TODO:`，不保留占位符。
8. 把 `.gitignore` 顶部说明改写为项目自己的标题，去掉 Cocoa 与 `project-init` 字样；在通用基线之上按技术栈追加构建产物与依赖目录，不加入与本项目无关的条目。能确定构建/测试命令就填 CI，不能确定就保留 `TODO` 与故意失败。
9. 清理模板专属文件与配置：
   - 删除 `CONTRIBUTING.md`、`.github/ISSUE_TEMPLATE/` 整个目录、`.agents/hooks/check_template.py`。
   - 删除 `assets/icon.svg`、`assets/icon-512.png`、`assets/icon-1024.png`；`assets/` 为空时一并删除。用户已提供品牌图标时，用同名文件替换而不是删除。
   - 从 `.github/workflows/ci.yml` 删除 `template-selftest` job，并从 `.agents/hooks/README.md` 删除 `check_template.py` 一节及其在 CI 说明中的对应句。
10. 删除不再需要的 `.gitkeep`。
11. 如果文档语言不是中文，同步修改 `AGENTS.md` ③ 的交流语言，并把保留的模板标题与说明翻成对应语言；不要中英文混写同一份文档。
12. 同步 `.agents/skills/system-design/SKILL.md` 的项目产物现状：
    - 阶段 0 产物表：产物名与文件名改为实际形态，表头「默认文件名」改为「文件名」，引导句改为「下表是本项目已确认的产物清单」；删除的产物标为「否 / —」；
    - 阶段 1–4 的写入路径改为实际文件名；删除的产物对应阶段改成一句「本项目不适用，跳过本节」，并清理正文中对它的引用，不保留会让人误创建文件的写入路径；
    - 末尾目录树改为实际产物；
    - 只改这些项目相关处，不改技能的原则、流程与质量检查。

执行时保持现有文件的 EOL 与 BOM；不要整文件重写只改几行的文档。

## 阶段 4：验证

逐项检查并报告：

```bash
# 1. 占位符应归零（README_en 若已删除则不检查）
targets="AGENTS.md README.md CHANGELOG.md LICENSE doc .agents"
[ -f README_en.md ] && targets="$targets README_en.md"
grep -R -n -E '\{\{[A-Z][A-Z0-9_]*\}\}' $targets

# 2. 版本演进标注、文档表格与钩子自测
python .agents/hooks/check_version_annotations.py .
python .agents/hooks/check_doc_tables.py .
python .agents/hooks/test_check_version_annotations.py

# 3. 根文件与目录
test -f AGENTS.md && test -f README.md
test -f CHANGELOG.md && test -f LICENSE
test -f .editorconfig
test -d doc/system-design && test -d doc/system-develop && test -d doc/history-version
test ! -f .template-version

# 4. LICENSE 版权人应已替换模板作者
! grep -q "SpeakingBottle" LICENSE

# 5. README 不应再是 Cocoa 模板说明
! grep -q "Cocoa" README.md
if [ -f README_en.md ]; then ! grep -q "Cocoa" README_en.md; fi

# 6. 初始化残留（技能自身除外；此时应无输出）
grep -R -n 'project-init' AGENTS.md README.md CHANGELOG.md doc .agents --exclude-dir=project-init
[ -f README_en.md ] && grep -n 'project-init' README_en.md || true

# 7. CHANGELOG 不应保留模板说明
! grep -q "本文件是从 Cocoa 模板创建" CHANGELOG.md

# 8. 模板专属文件与配置应已清理
test ! -f CONTRIBUTING.md
test ! -d .github/ISSUE_TEMPLATE
test ! -f .agents/hooks/check_template.py
! grep -q "template-selftest" .github/workflows/ci.yml
! grep -q "check_template" .agents/hooks/README.md
# 模板图标：应已删除；若替换为项目图标，其内容不应再含 Cocoa
if [ -f assets/icon.svg ]; then ! grep -q "Cocoa" assets/icon.svg; fi

# 9. 除 CHANGELOG 的溯源行外，不应再有 Cocoa 内容（技能自身除外；此时应无输出）
grep -R -n "Cocoa" AGENTS.md README.md LICENSE .gitignore doc .github .agents --exclude-dir=project-init 2>/dev/null
```

另外人工核对：

- [ ] `AGENTS.md` ② 的文档表与实际文件一致。
- [ ] README 与 README_en 的章节结构一一对应；若删除 README_en，README 目录树已移除引用。
- [ ] README / README_en 已改写为项目说明，没有 Cocoa 模板内容、模板横幅与 Wiki 链接。
- [ ] 四份设计产物中，保留的与删除的都有明确依据。
- [ ] `.agents/skills/system-design/SKILL.md` 的产物表、写入路径与目录树已同步为实际文件名。
- [ ] `.template-version` 已删除，`CHANGELOG.md` 初始条目含模板版本，且模板说明引用块已删除。
- [ ] `doc/system-design/*.csv` 每行列数与表头一致。
- [ ] `LICENSE` 的版权人与项目一致，已替换模板作者 `SpeakingBottle`。
- [ ] `CONTRIBUTING.md`、`.github/ISSUE_TEMPLATE/`、`.agents/hooks/check_template.py` 已删除，CI 无 `template-selftest` job。
- [ ] `assets/` 下的模板图标已删除；若替换为项目图标，文件中不再含 Cocoa 模板标识。
- [ ] 除 `CHANGELOG.md` 的溯源行外，全仓没有 Cocoa 模板内容；`.gitignore` 顶部说明已改写。
- [ ] 全仓没有 `project-init` 残留引用（技能自身除外）。
- [ ] 剩余 `TODO` 都是有意保留，并在汇报里列出。
- [ ] 没有编造技术栈、命令或需求。

## 阶段 5：交接与自删除

1. 汇报初始化结果：项目定位、保留/删除的设计产物、剩余 `TODO`、下一步。
2. **删除本技能**：确认初始化验证通过、用户已确认后，删除整个目录：

   ```bash
   # Git Bash / Linux / macOS
   rm -rf .agents/skills/project-init

   # PowerShell
   Remove-Item -Recurse -Force .agents/skills/project-init
   ```

   如果使用 Git，优先 `git rm -r .agents/skills/project-init`，让删除进入本次提交。

3. 检查是否还有 `project-init` 的残留引用：

   ```bash
   targets="AGENTS.md README.md doc .agents"
   [ -f README_en.md ] && targets="$targets README_en.md"
   grep -R "project-init" -n $targets 2>/dev/null
   ```

   如果 README 已重写为项目说明、`AGENTS.md` 没有点名该技能，应当无输出。

4. 建议提交（此时删除已包含在变更中）：

   ```bash
   git add -A
   git commit -m "初始化：<项目名> 项目骨架"
   ```

   如果目录还不是 Git 仓库，先询问是否 `git init`。

5. 告诉用户下一步：运行 `system-design` 技能，完成第一版需求与实现指南。

## 红线

- 不在模板源仓库运行本技能。
- 不覆盖已初始化的项目；「重新初始化」必须逐项确认。
- 不替用户选技术栈、编造命令或填写假需求。
- 不删除用户已有内容；只处理模板占位符与用户确认过的文件。
- 删除 `project-init` 之前必须完成验证；删除后不要再声称「可以重新运行 project-init」。
