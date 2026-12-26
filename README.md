> **模板仓库**：点击 “Use this template” 创建新项目，再运行 `project-init` 完成初始化。初始化会把本 README 改写为项目自己的说明。

<p align="center"><img src="assets/icon.svg" width="104" height="104" alt="Cocoa"></p>

<p align="center"><a href="README.md">简体中文</a> · <a href="README_en.md">English</a></p>

<h1 align="center">Cocoa</h1>

<p align="center">面向 AI 协作开发的项目模板：需求、设计、实现、验证、发布各有其位。</p>

## 项目简介

Cocoa 是面向 AI 协作开发的项目模板。它不绑定技术栈，也不提供业务代码，而是把「人和 AI 智能体如何一起长期开发一个项目」所需的约定、文档结构、版本流程与质量门禁固化成可复制的骨架。

- **文档是权威来源**：业务语义写在 `doc/system-design/`，代码与文档保持同口径。
- **阶段门控**：需求、设计、实现、验证、发布、归档逐阶段推进，每个阶段确认后才进入下一阶段。
- **能自动检查的不靠记忆**：重复出现的问题升级为钩子或 CI 检查，而不是长期留在评审报告里。
- **版本有迹可循**：每个版本都有实现指南、测试报告与归档记录。
- **按影响面验证，收尾集中成文**：开发期只跑受影响测试，修 bug 保留能复现问题的回归断言；代码冻结后做一次全量回归，再把最终口径一次性同步到全部活文档，避免边改边回填。
- **一次只推进一个未发布版本**：当前版本完成发布（tag、Release、PR 合入 `Cocoa`）并归档收口前，不开始下一版本的开发，避免多个“做完但未发布”的版本堆在一起。

适用于 Web / API / CLI / 桌面 / 数据管道 / 游戏等任意软件项目；不适用于一次性脚本与临时验证代码。

## 快速开始

1. 在 GitHub 点击 **Use this template** 创建新项目，或直接复制本仓库。
2. 在新项目的 AI 会话中运行 `project-init` 技能：它访谈项目需求、清理占位符、取舍设计产物，并把 `README`、`AGENTS.md`、`CHANGELOG.md`、`LICENSE` 改写为项目自己的内容，完成后删除自身。
3. 运行 `system-design` 技能，完成第一版需求分析与实现指南。
4. 按 `AGENTS.md` 的工作流逐版本开发。

> 新项目从模板创建后，CI 会保持红灯，直到把 `.github/workflows/ci.yml` 的 `build-test` 换成项目自己的构建与测试命令。这是刻意设计：未配置的 CI 不应该显示为绿色。

## 目录结构

```
.
├── .agents/
│   ├── hooks/                 仓库卫生钩子
│   └── skills/                智能体技能（project-init、system-design）
├── .github/                   CI 与 PR 模板
├── assets/                    仓库图标（SVG / PNG）
├── doc/
│   ├── system-design/         设计文档（需求与设计权威来源）
│   ├── system-develop/        开发文档（机制、测试、回归等）
│   └── history-version/       历史版本归档
├── .editorconfig              编辑器统一配置
├── AGENTS.md                  智能体工作指引
├── CHANGELOG.md               版本变更记录
└── README.md / README_en.md   项目说明
```

## 文档

| 文档 | 用途 |
|---|---|
| `doc/system-design/` | 设计文档：数据字典、页面/交互设计、业务流程/功能设计、权限矩阵/接口清单 |
| `doc/system-develop/` | 开发文档：项目机制、测试策略、回归清单等 |
| `doc/history-version/` | 历史版本归档：实现指南与测试报告 |
| `AGENTS.md` | 智能体工作指引 |
| `CHANGELOG.md` | 版本变更记录（模板自身的版本见 [Releases](https://github.com/SpeakingBottle/Cocoa/releases)） |
| [Wiki](https://github.com/SpeakingBottle/Cocoa/wiki) | 项目说明与操作指南（中英文） |

## 开发工作流

> **本仓库的分支**：`Cocoa`（默认分支）是 Cocoa 模板源仓库的集成分支；`Mousse` 是同一仓库中另一套模板的分支，两条历史互不合并。由本模板派生出的新项目使用自己的集成分支（默认 `main`），不受源仓库分支名影响。

> **`Cocoa` 只经 PR 合入**：所有进入 `Cocoa` 的变更都必须从最新 `Cocoa` 拉出开发分支、推送并创建以 `Cocoa` 为目标的 Pull Request；PR 的 CI 必须全绿后才能合并，禁止直接向 `Cocoa` 推送，也禁止绕过 PR 合并。

1. 需求与设计：使用 `system-design` 技能产出设计文档与实现指南。
2. 版本准备：先确认上一版本已发布完成并归档；再从最新 `Cocoa` 拉版本分支（`feature/vX.Y.Z` 或 `fix/vX.Y.Z`），同步版本号，在 `CHANGELOG.md` 记录变更。
3. 开发实现：按实现指南逐 Task 开发；只跑受影响测试与静态检查，必要的真机检查限定在改动影响范围；语义决定与验证证据简要记入实现指南。
4. 冻结验证与文档收口：代码和测试冻结后运行一次全量检查、端到端/真机验收与回归清单；再用一个集中步骤同步全部活文档并定稿 `CHANGELOG.md`，纯文档改动不重跑产品测试。
5. 发布：确认文档已收口、CI 绿后打 tag、创建 release，并通过以 `Cocoa` 为目标的 PR 将版本分支合入 `Cocoa`；PR 的 CI 必须全绿后才能合并，确认 MERGED 后删除源分支。
6. 归档：只移动已收口的文档到 `doc/history-version/`，更新版本文档链接与状态。

细节见 `AGENTS.md`。

## 许可证

本项目使用 MIT 许可证，见 [LICENSE](LICENSE)。
