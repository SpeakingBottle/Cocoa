> **模板仓库**：点击 “Use this template” 创建新项目，再运行 `project-init` 完成初始化。初始化会删除本说明。

<p align="center"><a href="README.md">简体中文</a> · <a href="README_en.md">English</a></p>

<h1 align="center">{{PROJECT_NAME}}</h1>

<p align="center">{{ONE_LINE_POSITIONING}}</p>

## 项目简介

{{PROJECT_DESCRIPTION}}

## 快速开始

> 以下命令在项目初始化时填写；技术栈未定的写成 `TODO:`，不保留占位符。

```bash
# 安装依赖
{{INSTALL_COMMAND}}

# 启动
{{START_COMMAND}}

# 运行测试
{{TEST_COMMAND}}
```

## 目录结构

```
.
├── .agents/
│   ├── hooks/                 仓库卫生钩子
│   └── skills/                智能体技能
├── .github/                   CI 与 PR 模板
├── doc/
│   ├── system-design/         设计文档（需求与设计权威来源）
│   ├── system-develop/        开发文档（机制、测试、回归、技术债）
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
| `doc/system-develop/` | 开发文档：项目机制、测试策略、回归清单、技术债 |
| `doc/history-version/` | 历史版本归档：实现指南与测试报告 |
| `AGENTS.md` | 智能体工作指引 |
| `CHANGELOG.md` | 版本变更记录 |
| [Wiki](https://github.com/SpeakingBottle/Cocoa/wiki) | 项目说明与操作指南（中英文） |

## 开发工作流

1. 需求与设计：使用 `system-design` 技能产出设计文档与实现指南。
2. 版本准备：拉版本分支，同步版本号，在 `CHANGELOG.md` 记录变更。
3. 开发实现：按实现指南逐 Task 开发、验证、提交。
4. 验证与审查：跑分层测试、回归清单与 CI。
5. 发布：打 tag、创建 release、合并到默认分支。
6. 归档：移入 `doc/history-version/`，更新 CHANGELOG 与 README。

细节见 `AGENTS.md`。

## 使用本模板

> 初始化完成后删除本节。

1. 复制本模板到新项目目录，或使用 GitHub 的 “Use this template”。
2. 在 AI 会话中运行 `project-init` 技能：它会访谈项目需求、清理占位符、确定设计产物，并在完成后删除自身。
3. 运行 `system-design` 技能，完成第一版需求与实现指南。
4. 按 `AGENTS.md` 的工作流开发。

## 许可证

本项目使用 MIT 许可证，见 [LICENSE](LICENSE)。
