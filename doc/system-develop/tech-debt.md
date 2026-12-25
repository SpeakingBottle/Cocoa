# 技术债台账

> 台账记录真实存在、尚未关闭的维护成本与验证边界，不把体量或风格偏好当 bug。门禁基线只许调低；修掉一项同步更新本表与测量脚本/CI。当前数据来自 2026-12-25 本地实测，冻结收口时以最终产物重测。

## 一、规范基线与自动化水位

| 项 | 当前水位 | 守护 | 规则 |
|---|---|---|---|
| 后端单测 | `ruoyi-demo` 25 个（Policy 5 + Service 20）；全模块共 25 | `mvn -B -ntp test`，CI `backend` | 改动受影响范围必过；修 bug 补回归断言；冻结跑全量 |
| 后端打包 | `backend/ruoyi-admin/target/ruoyi-admin.jar` 约 83.7 MiB | `mvn -B -ntp -DskipTests package`，CI | 只产构建物不入库 |
| 覆盖率 | JaCoCo 只统计不设阈值 | CI 汇总各模块 jacoco.csv | 先建基线再决定是否收紧；不拿低覆盖模块平均掩盖业务 |
| ESLint | 0 error / 252 warning，上限 252 | `frontend/package.json` 的 `--max-warnings` | 只降不升；新文件零新增 |
| vue-tsc | 存量 173 条，基线 173 | `frontend/typecheck-baseline.json` 与 `npm run typecheck` | 新写/重写慕斯文件 0 error；修旧只降基线 |
| 静态契约 | `e2e/run.py static` 5 项 | CI `repo-gate` | 新增约定优先升级为脚本；纯源码秒级，不连服务 |
| 模板自测 | `check_template.py` 校验模板源并临时副本模拟初始化 | CI `template-selftest` | 模板源状态坏或初始化残留即红；初始化后自动跳过并删除 |
| 版本标注/CSV/钩子自测 | `check_version_annotations.py`、`check_doc_tables.py`、钩子自测 | CI `repo-gate` | 活文档只写当前口径；误报需写清豁免 |
| 卫生扫描 | 冲突标记、私钥、禁止文件、原内部业务标识、版本一致 | CI `hygiene` | 规则本身不参与误报；只扫受跟踪文本 |

## 二、未关闭事项

| 编号 | 范围 | 现状 | 影响 | 处置计划 |
|---|---|---|---|---|
| TD-01 | 前端类型检查 | 若依原生管理/监控页面与少量上传组件存在 173 条存量 `vue-tsc` 错误；新写/重写页面 0 error | 新改动受棘轮保护，重构旧页面可能踩空属性 | 每版优先修高频原生页：`$refs` 断言、模板事件签名、API 可空字段收窄；逐次调低基线 |
| TD-02 | 前端 ESLint warning | 原生页面/组件存量显式 any、prop 变更等约 252 条，`--max-warnings` 锁定 | 不能直接启用零 warning 门禁 | 按文件清零并调低上限；新文件不新增 |
| TD-03 | Mapper 真库自动集成 | 数据范围、半开日期、CAS 影响行数由 Mockito、XML 审阅、真实 HTTP 场景和手工 MySQL 实跑覆盖；尚未接 Testcontainers 自动建容器 | CI 无法独立发现方言、索引或 collation 退化 | 下一版本增加 MySQL Testcontainers 或独立 integration profile，断言三角色列表/详情/并发更新；本版由 `demo_ticket_lifecycle.py` 与验收实跑补证，报告如实写结果 |
| TD-04 | 浏览器端到端自动化 | 已有真实 HTTP 生命周期脚本；尚未引入 Playwright/Cypress 自动驱动浏览器 | 五皮肤×明暗、公告已读、锁屏、窄窗口、无障碍与真实表单交互仍需人工回归 | 冻结前按回归清单人工验收并截图；后续补登录、皮肤、工单主路径与键盘操作自动化 |
| TD-05 | Docker 容器实跑环境 | 仓库提供四服务 Compose、Dockerfile、健康检查与 Nginx 配置；本机 Docker 守护进程不可用，仅能 `config` 渲染与真实主机进程验收 | 镜像构建、容器健康、卷权限、Nginx 反代未由本次容器实跑证明 | 在可用 Docker 环境执行 `docker compose up -d --build`，按上线检查记录四服务健康、登录、头像/附件路径与重启数据持久化 |
| TD-06 | 原生上传直链基线 | 后端 `/profile/**` 允许匿名读取；Compose 用 Nginx 只放行 `/profile/avatar/` GET/HEAD，其余 `/profile/` 403，后端端口不对外发布 | 若绕过 Nginx 直连后端，附件直链限制不生效 | 后续改为受控下载接口或签名 URL；变更前保持后端不对外暴露；新项目部署时保留该边界 |
| TD-07 | 默认管理员 | 基线保留若依公开默认 `admin` 与初始口令散列；README 要求首次登录改密 | 直接暴露未改密实例有风险 | 公网/演示环境不得直接上线；后续可做首次登录强制改密；测试账号不入库 |
| TD-08 | 模板自动换品牌的范围 | `project-init` 自动替换品牌字符串、版权与路径并重置 CHANGELOG；原创 Logo/背景、README 叙述、项目定位需人工重写或替换；`ms-` 令牌与 `com.ruoyi` 包名不随品牌改 | 初始化后若只跑脚本，界面仍可能显示慕斯占位美术或模板说明 | 技能明确人工交接清单；新项目有原创资产后再验收视觉；不得把机械改名说成品牌设计 |

## 三、维护规则

- 新增技术债写清现状、影响、可执行的处置计划与责任范围；环境缺失造成的未验证项也登记，但不伪装成已修。
- 修复后同步：改代码/测试 → 重测受影响项 → 调整棘轮基线或脚本 → 更新本表与相关活文档 → 中文提交。
- 体量阈值若未来加自动报告，优先看长实现类、页面与契约脚本；体量本身不是缺陷，不设为构建红牌。
