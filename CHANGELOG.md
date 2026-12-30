# 变更日志

本文件记录慕斯模板自身的工程变更，使用中文标题与中文说明；面向使用者的版本说明在 `frontend/src/config/releaseNotes.ts`。由 `project-init` 派生的新项目会重置本文件并从自己的 `[未发布]` 开始，只保留基于慕斯模板初始化的溯源条目。

## [0.2.2] - 2026-12-30

本版为慕斯模板的审查修复版本，产品版本由 `0.2.1` 同步为 `0.2.2`。只修复已确认的代码缺陷、文档口径偏差与旧残留，不新增业务功能、不改数据库结构、不改已发布版本脚本。版本号说明：审查修复初稿曾按用户首次确认的 `v1.1.7` 编写（该序列属于 Cocoa 模板），经用户指出后、在合并与发布前已统一更正为 `v0.2.2`（Task8），未产生对外 `v1.1.7` 发布物。

### 公告未读与已读边界

- 顶栏公告 `listTop` 的 `unreadCount` 改为调用 `selectUnreadCount` 统计全部正常公告的总未读数，不再只统计限量返回的 5 条列表；公告超过 5 条时角标不再低估。
- 铃铛「全部已读」改为只提交当前列出且未读的公告，接口成功后按实际标记数量扣减角标，不再直接清零；单条/批量标记失败时保持未读状态，不再提前把本地显示改成已读。
- 已读记录写入改为只对仍存在且 `status='0'` 的公告生效，已关闭、不存在或空值的公告 ID 不产生孤儿已读记录；删除公告与清理其已读记录加同一事务，任一步失败整体回滚。

### 用户工号生命周期

- 工号唯一性校验 `checkUserNameUnique` 不再过滤 `del_flag='0'`，与覆盖逻辑删除行的 `uk_employee_id` 唯一约束同口径；新增或编辑为历史已删除工号时返回明确的「工号已存在」，不再通过校验后落到数据库唯一键异常。
- 工号创建后不可修改：`SysUserController.edit` 读取库中用户并比对工号，清空仍返回「工号不能为空」，改为其他工号明确返回「工号创建后不可修改」，不再出现接口校验了唯一性却因 Mapper 不更新 `employee_id` 而静默忽略的情况。编辑弹窗本就不提供工号输入项，本次把该约束在接口层显式化。
- `SysUserServiceImpl` 抽出 `prepareEmployeeIdForInsert` 供后台新增、`registerUser`、导入新用户共用：空工号在事务内从 `sys_employee_sequence` 行锁分配下一个可用 B 系列工号；显式 `Bnnnn` 工号 trim 后推进序列；非 B 格式按自定义工号保留。`registerUser` 补上 `@Transactional`；`importUser` 新用户改走代理的 `insertUser` 事务入口，空工号自动分配、显式工号推进序列，历史逻辑删除工号提示不可复用，导入提示统一称「工号」。
- 登录/注册的工号长度限制由 2–20 调整为 1–30，与 `sys_user.employee_id varchar(30)` 及用户新增/编辑校验对齐，后台创建的长工号可正常登录与注册；`SysRegisterService` 去除工号首尾空白，提示语统一为工号口径，i18n 中「账号删除」「帐户锁定」改为工号/工号锁定。
- 前端注册页同步 1–30 长度规则与 `maxlength=30`，提交前 trim；注册成功提示去掉 `dangerouslyUseHTMLString` 的 HTML 拼接，改为纯文本提示；登录/注册页及用户状态管理中的「注册账号」「使用已有账户登录」「账号密码登录」改为工号口径。

### 人员展示、字典校验与排序白名单

- 统一 SQL 派生展示名与 `PersonNameUtils.display`、前端 `formatPersonName` 的规则：先 `TRIM`，缺昵称回退工号、缺工号回退昵称，昵称与工号相同不重复拼接，用户记录缺失时为空串由前端显示占位符。覆盖示例工单列表/详情/流转记录的申请人、受理人、最近更新人、操作人，公告创建人，登录日志登录人员，操作日志操作人员，定时任务创建人，以及用户联表的创建者/更新者展示名。修复了自助注册（昵称=工号）等场景下展示名重复为「B0001B0001」的问题。
- 示例工单列表的人员列排序改用与展示同一派生列别名（`applicant_name`/`handler_name`）做 `utf8mb4_zh_0900_as_cs` 拼音排序，展示与排序口径一致。
- `SysDictDataMapper.selectDictLabel` 只匹配 `status='0'` 的启用字典项；示例工单提交/编辑时停用的类型或优先级返回 400「工单类型/优先级不合法」，不再被接口接受。
- `SysJobController.list` 弃用原生 `startPage()` 透传排序列，改用 `MousseSortUtils.startPage` 白名单（`createTime`、`createByName` 拼音）；`e2e/frontend_contract.py` 增加对应守护，并修正 `UserSelect.vue` 契约路径使其不再静默跳过，新增公告未读/已读写入、SQL 派生名去重与启用字典校验的静态断言。

### 文档、模板初始化与旧残留清理

- `doc/system-design/03-business-flow.md` 同步当前口径：项目初始化保留首页与操作指南（仅移除示例工单章节并把个人中心顺延为第五章）；内置人员默认不弹改密提示但应尽快自行改密；显式 Bnnnn 在新增/注册/导入推进序列；工号创建后不可修改；部署说明区分模板源三份脚本与新项目两份基线；快捷入口按用户主键 `userId` 存 `localStorage`。
- `doc/system-design/01-data-dictionary.csv` 的创建者示例由旧 `admin` 改为 `B0001`，补充工号创建后不可修改，删除流转日志不存在的「列表执行时间支持排序」描述；`02-page-design.md` 更新顶栏入口顺序与锁屏位置、铃铛未读与「全部已读」语义、快捷入口存储键、工单空态默认文案「暂无数据」、详情抽屉宽度与工号不可修改约束。
- `README.md` 与 `doc/system-develop/deployment.md` 用 `init:replace` 条件区块补齐模板源示例增量 `mousse_v0.1.0.sql` 的执行/首启说明，派生项目收尾时整块移除；`finalize_project.py` 注册新片段并保持生成项目只保留两份基线。README 默认工号表述改为通用「下一个可用 B 系列工号」，`local-rebuild.md`、`regression-checklist.md` 与生成的 `releaseNotes.ts.tmpl` 同步工号不可修改口径。
- 操作指南与前端文案清理：顶栏顺序与当前界面一致、工号创建后不可修改、点击工号查看详情；`AppMain` 移除已不存在的 `/monitor/operlog`、`/monitor/logininfor`、`/monitor/cache/cacheList` 说明项；清理 `MousseChangelog` 的移动端「我的」页、`useThemeMode` 的 `4.7.0`、`theme.ts` 的「流程配置/移动端卡片」、`api/system/role.ts` 的「流程配置」、`Sidebar` 的父项目示例等旧注释残留；删除未被引用且硬编码旧账号 `admin/editor` 的 `validUsername`；`PersonNameUtils`/`person.ts` 示例改为「慕斯B0001」「陈博文B0100」并同步单测。
- 版本元数据同步为 `0.2.2`：`.template-version`、Maven 父工程与六个子模块父版本、`ruoyi.version`、前后端与部署 `application.yml`、Compose 头与前后端镜像标签、`package.json` 与 `package-lock.json` 根版本、`settings.ts`、`releaseNotes.ts` 与 README 当前版本。

### 工程门禁

- **模板发布标签 CI 修复**：`.github/workflows/ci.yml` 的 tag 一致性步骤原先直接用 `GITHUB_REF_NAME` 去掉 `v` 后匹配 `CHANGELOG.md`，对带 `-Mousse`/`-Cocoa` 后缀的模板标签必然误报缺节（历史 `v0.2.1-Mousse` 的 hygiene job 实测失败 `CHANGELOG.md missing [0.2.1-Mousse]`）。现先剥离 `-Mousse`/`-Cocoa` 模板后缀再匹配纯语义化版本节；`e2e/version_contract.py` 增加对应守护，避免模板发布 tag CI 被误拦。

### 自测与验证

- **后端全量单测与打包**（Windows 11，JDK 21.0.5 以 release 17 构建，Maven 3.9.14）：`cd backend && mvn -B -ntp clean package` **BUILD SUCCESS**（0.2.2 最终冻结代码复跑 41.3 秒）：`ruoyi-common` 9、`ruoyi-system` 10（含新增 4 项注册/导入工号用例）、`ruoyi-demo` 25，合计 **44 个测试**通过，0 失败/错误/跳过；`ruoyi-admin/target/ruoyi-admin.jar` **87,802,405 字节**。
- **前端检查**（Node 24.19.0 / npm 11.1.0，`npm ci` 后）：`npm run lint` 退出码 0，**0 error / 247 warning**（上限 252）；`npm run typecheck` 退出码 0，**169 条 = 基线 169**；`npm run build:prod` 成功，`dist` 295 个文件、约 5.4 MiB。
- **静态契约与钩子**：`python e2e/run.py static -v` **5/5 通过**（版本四处一致 0.2.2、SQL 契约、权限四方对账、前端契约含新增守护、Vue SFC 87 个文件）；`python .agents/hooks/check_version_annotations.py .`、`check_doc_tables.py .`、`test_check_version_annotations.py`（18 项）通过；`python -B .agents/hooks/check_template.py .` **246 项通过**，`python -B .agents/hooks/check_template.py . --with-build` **253 项检查通过**（含两阶段初始化、收尾后生成项目静态契约与残留扫描，以及生成项目的真实 `mvn package`、`npm ci`/lint/typecheck/生产构建冒烟）；`git diff --check` 通过。
- **真实服务回归**：在一次性临时目录初始化独立 MySQL 8.0.43 实例（`127.0.0.1:3308`），新建可丢弃库导入 `ry_20260417.sql` → `quartz.sql` → `mousse_v0.1.0.sql`（示例增量重复执行验证幂等，32 张表、4 名内置人员、4 个角色、15 条角色授权、7 项参数），仅在该临时库关闭验证码；用最终 `0.2.2` jar 连接该库与本机 Redis 10 号库在 `127.0.0.1:18080` 启动专用实例（调试过程中的前几轮临时实例使用过 11–13 号库，只写入本次登录令牌与配置/字典缓存键，未清空本机 Redis），`GET /captchaImage` HTTP 200。`python e2e/run.py local -v` **2/2 场景通过、63 项断言**：原生基线 44 项（含新增：编辑改成其他工号被明确拒绝且原值不变、逻辑删除的 B0050 不可复用并提示「工号已存在」、6 条正常公告+1 条关闭公告下 `unreadCount=6` 且只列最近 5 条、单条/重复标记幂等、关闭公告不写已读、批量已读后角标由 5 扣减为 1 而非清零、列表外最后一条读后为 0）；示例工单 19 项。另用临时 HTTP 脚本实测：开启自助注册后注册显式 `B0070`（首尾带空白）成功且随后自动分配为 `B0071`；昵称与工号相同的 `dupcheck` 登录后登录日志展示名只显示一次；示例工单按 `applicantName`/`handlerName` 升序均返回 200；停用 `demo_ticket_priority.urgent` 后提交返回 400「工单优先级不合法」、启用值 `medium` 仍可提交成功。测试完成后已终止本次专用后端与临时 mysqld，并删除本次创建的 `D:/tmp/mousse-review-*` 临时数据目录；未触碰本机 3306 的既有 MySQL 数据。
- **未执行边界**：未重新做浏览器界面、五皮肤/明暗、窄窗与读屏验收；未实跑 Docker 容器（本机 Docker 守护进程不可用，仅做 Compose 配置渲染）；未执行任何真实服务器部署。用户于 2026-12-30 指示「进行版本收尾」，按 `AGENTS.md` 视为人工复核确认通过并授权按规定顺序推进；实际远端 CI、PR 合入、标签与发布记录在归档后的测试报告中追加。

## [0.2.1] - 2026-12-26

本版修复模板在派生采购后台实测与复核中暴露的接入问题，并调整初始化体验；通用后台功能与演示业务流程保持不变。

### 登录与初始密码体验

- 基线参数 `sys.account.initPasswordModify` 默认值由 `1` 改为 `0`：新建项目的内置管理员与新用户首次登录后不再自动弹出「您的密码还是初始密码，请修改密码！」提示。用户可在「个人中心 → 修改密码」主动修改；管理员仍可在参数设置中显式开启初始密码修改策略或密码有效期提醒，原生可选能力保留。
- 操作指南、README、初始化生成的用户更新说明与实现指南同步口径：强调首次登录后仍应尽快自行修改公开占位口令，不再声称系统会默认弹窗提醒。

### 项目初始化：起始版本由用户确认

- `init_project.py` 新增必填参数 `--version`；访谈阶段明确询问新项目从哪个版本号开始，不再静默沿用模板版本。输入采用宽容规范化：`1.0`、`1.0.0`、`v1.0.0`、`V1.0.0` 均可，自动去掉前导 `v/V`、将缺省的小版本/修订号补为 0、去掉数值段前导零；`v1.0-beta` 这样的写法规范化为 `1.0.0-beta`，预发布后缀保留。只有无法识别为版本的输入（如 `abc`、`1.0.0.0`）才提示重新输入；缺少 `--version` 时由参数解析拒绝且不写入任何文件。
- 起始版本同步写入 Maven 父工程与全部子模块父版本、`ruoyi.version`、`frontend/package.json` 与 `package-lock.json` 根版本、`frontend/src/settings.ts`、当前 `releaseNotes.ts` 条目、后端与部署 `application.yml`、Compose 头部版本与前后端镜像标签；示例增量 SQL、用户更新说明、实现指南与测试报告文件名均按项目起始版本生成，第三方依赖版本保持不变。
- 初始化状态升级为 schema 2，分别记录模板真实版本与项目起始版本；`finalize_project.py` 校验产品元数据与项目起始版本一致后继续，CHANGELOG 同时保留模板溯源与项目起点。`project-init/SKILL.md`、README 与模板自测同步更新。

### 项目初始化：保留操作指南

- 操作指南不再是初始化清理对象：顶栏入口、`/guide` 独立页面、静态路由、检索与通用章节随派生项目保留，可直接作为新项目的帮助页面基础。
- 模板专属的示例工单章节拆分到 `frontend/src/views/guide/demo.ts`；模板源仍完整展示示例说明。收尾器仅删除该文件与 `content.ts` 中的引用，移除示例章节后把「个人中心与常见问题」由第六章顺延为第五章，避免目录空号；页面标题改为中性文案「系统操作指南」。
- 生成的 README「初始化待办」、实现指南与用户更新说明改为提示团队按自身菜单、角色与业务流程修订通用指南并补充业务章节；示例模块清理范围不变。

### 后端接入与工程提示

- `mybatis-config.xml` 开启 `mapUnderscoreToCamelCase=true`：业务实体使用 `resultType` 查询时，`create_time`、`applicant_id` 等下划线列自动映射为驼峰属性，修复实测中实体字段为 null 导致归属判断错误的问题；原生显式 `resultMap` 与联表别名不受影响。`project-development.md` 补充自动映射适用边界。
- `project-development.md` 补充数据库序列表并发递增注意点：不要用 `INSERT IGNORE` 建键后再 `SELECT ... FOR UPDATE`，应使用 `INSERT ... ON DUPLICATE KEY UPDATE next_value = next_value` 直接取排他锁，并配多线程真库回归。

### 协作指引整理

- 重整 `AGENTS.md`：文首新增「硬约束速览」H1–H9，把人工复核硬门禁、仅本地提交、发布前置条件、先验证再声明、开发期只跑受影响范围、服务端权限与事务、凭据不入库、不可逆操作授权、范围与中文交付提升为最高权重条款；其余章节只保留执行细节并引用编号，减少授权、测试与发布规则的重复铺陈。
- 第五部分拆分为后端与数据、前端与设计系统、列表排序、人员口径、默认工号、自动化门禁六个小节；三项默认设计规则各立标题并标注「必须遵守」，把前端交互、后端白名单、数据库排序规则、命名、默认工号分配边界与验证义务改为短条目，便于逐项检索和核对。根文档同源派生，初始化后的项目自动继承同一结构。

### 自测与验证

- **最终冻结代码全量验证**（2026-12-26，Windows 11，本机 JDK 21.0.5 / Maven 3.9.14 以 release 17 构建，Node 24.19.0 / npm 11.1.0，Python 3.12.12）：
  - 后端 `mvn -B -ntp clean package` **BUILD SUCCESS**（53.5 秒）：`ruoyi-common` 9、`ruoyi-system` 6、`ruoyi-demo` 25，合计 **40 个测试**通过，0 失败/错误/跳过；`ruoyi-admin/target/ruoyi-admin.jar` **87,801,358 字节**。
  - 前端 `npm run lint` 退出码 0，**0 error / 247 warning**（上限 252）；`npm run typecheck` 退出码 0，**169 条 = 基线 169**；`npm run build:prod` 成功（45.57 秒），`dist` 295 个文件、约 6.0 MB。
  - `python e2e/run.py static -v` **5/5 通过**（版本四处一致 0.2.1、SQL 默认不改密提醒与幂等、权限四方对账、前端指南/皮肤/排序契约、Vue SFC 87 个文件）；版本标注钩子、CSV 列一致性、文档钩子自测 18 项、本地卫生与版本对齐扫描、`git diff --check` 均通过。
  - `python -B .agents/hooks/check_template.py . --with-build` **通过 244 项检查**：以 `--version v1.4` 规范化为 `1.4.0` 在临时副本完成初始化与收尾，验证常见版本写法、不可识别输入拒绝与不写入、项目元数据、指南保留及示例章节移除；生成的临时项目真实执行 Maven 测试打包、`npm ci`、lint、typecheck、生产构建全部成功。
  - 真实服务回归：在一次性隔离库 `mousse_v021_e2e`（本机 MySQL 8.0.43 的 3307 专用实例）与 Redis 15 号库上，用最终 jar 在 `127.0.0.1:18080` 启动专用实例并关闭该库验证码；`python -I -X utf8 e2e/run.py local -v` **2/2 场景通过、47 项断言**（原生基线 28 项、示例工单 19 项）。用 `pwd_update_date=NULL` 的内置示例用户 B0002 实测 `/getInfo`：`isDefaultModifyPwd=false`、`isPasswordExpired=false`，确认新库默认不再触发初始改密提示。专用后端已停止，测试数据仅留在该一次性库。
  - `docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet` 退出码 0；Docker 守护进程不可用，未实际构建镜像或运行四容器。
- **未执行边界**：未在独立 JDK 17 / Node 22 / Redis 6+ 上复跑（本机运行 Node 24、Redis 版本低于建议）；本轮没有新增浏览器自动化、截图、读屏或减少动效实测；未执行容器实跑与任何真实服务器部署。`v0.2.1` 没有已确认的部署目标，系统部署阶段结论为**未部署**。本地证据日志在仓库外 `D:/Caihe-local/template-v021-final-*.log`，测试报告见 `doc/history-version/test-report/v0.2.1-test-report.md`。

## [0.2.0] - 2026-12-26

本版聚焦模板自身的文档与协作治理、初始化部署协作以及默认头像与视觉资产；通用后台功能、示例流程与已有数据结构保持不变。用户已完成人工复核并确认收尾，版本冻结、归档并发布。

### 文档与协作治理

- 版本发布流程补齐最后一步——分支清理：确认远端提交与 CI 后切回目标集成分支，安全删除本次已完全合入的本地及远端版本分支，再开下一版本；发布授权只覆盖本次已合入的版本分支，其它分支、仓库设置与保护规则仍需单独确认。同时收敛工作流重复：`AGENTS.md` ④ 是阶段顺序、授权与分支规则的唯一真源，README、派生文档、清单、技能与模板只保留本领域要点或导航摘要并引用真源；删除 `finalize_project.py` 中重复整段流程的注入片段，只对项目名、定位与部署目标等必要差异做最小替换。`check_template.py` 改为检查唯一真源、生成项目继承及“其它文档不复述分支清理命令”，不再要求各文档复制同一套步骤。
- 根 README 参考旧 `main` 的简洁写法重写：顶部居中展示慕斯系统图标、名称与品牌语，按项目简介、快速开始、Docker Compose、派生新项目、目录结构、开发工作流、文档导航、质量与许可组织。开发工作流按复核反馈对齐参考项目既定节奏的八步顺序：需求与设计 → 版本准备 → 开发实现 → 人工复核 → 全面审查 → 系统部署 → 版本归档 → 版本发布；人工复核确认后紧接全面审查，全面审查通过后紧接系统部署，系统部署阶段结束才归档与自动发布，不再把部署写在发布之后。派生项目 README 模板同步采用图标、品牌语、独立开发工作流与质量门禁章节。
- `AGENTS.md` 成为唯一文档导航，统一文档职责、权威归属与按任务选读。删除独立的 `doc/system-develop/tech-debt.md` 与文档索引草案；测试分层、棘轮口径和浏览器/容器尚未自动化边界维护在 `testing-strategy.md`，各版本实测计数与证据写入测试报告；部署与口令风险回到部署/上线文档，不再生成或引用独立“债务”文件。旧 `main` 本来不含该文件，应用户要求另行清理其 `AGENTS.md`、`README.md`、`README_en.md` 的残留文字引用并推送（`8c57525`），其历史仍不参与模板版本合并。
- 明确模板自身以 `admin-penal` 为集成分支、派生项目以自己 `main` 为集成分支；从集成分支拉 `feature/vX.Y.Z`/`fix/vX.Y.Z`。人工复核确认、全面审查通过、系统部署阶段完成且版本归档后，版本发布自动执行 push、tag、GitHub Release、合回对应集成分支并清理本次本地及远端版本分支，不再逐次请示。系统部署是全面审查之后、归档之前的独立阶段：仅针对已确认目标实际执行并验证，无目标或未要求部署时如实记录“未部署”；发布脚本不连接服务器。旧 `main` 不作为模板发布目标。
- 按人工复核反馈精简协作规则：根 `AGENTS.md` 与派生项目文档不再包含「任务完成定义（DoD）」与「⑥ 安全与发布红线」两节，保留①–⑤、八步工作流、质量门禁、发布授权与部署边界等其余约定；`README.md` 的入口指引改指交互协议、提交约定与工作流规则，根与派生 `project-development.md` 的治理资产摘要同步去掉 DoD、红线。`check_template.py` 断言根与生成 `AGENTS.md` 仍含人工复核硬门禁且不再含这两节。
- `AGENTS.md` 明确“进行版本收尾”的授权语义：用户说“进行版本收尾”（或含义相同的明确指示），即表示人工复核完毕并确认通过，授权从“全面审查”按固定顺序连续推进到版本发布，中途无需再次请示；质量门禁、用户可见变更的重新复核与不可逆服务器操作的单独授权边界不变。活文档只写当前口径：`doc/system-design/02-page-design.md`、`03-business-flow.md` 标题移除版本号，系统设计、根 README 与 `system-design` 技能中的历史变更措辞改写为当前契约或范围，不再在活文档中罗列用户更新日志的具体版本条目或硬编码当前版本文档路径。
- 根活文档改为通用模板口径并与派生文档单一同源：`README.md`、`AGENTS.md`、`project-development.md`、`testing-strategy.md`、`deployment.md`、`local-rebuild.md`、`regression-checklist.md`、`go-live-checklist.md`、`e2e/README.md` 与 PR/Issue 表单不再展开慕斯自身的演示角色、示例工单细节、测试/warning 计数或维护历史；实测数字只写版本测试报告，示例与模板维护说明留在根仓库自身材料。需要项目化的定位、部署目标、分支与初始化待办用显式 `init:replace` 区块替换，模板专用内容用 `init:drop` 区块在收尾时删除。

### 初始化与部署协作

- `project-init` 访谈新增“是否已有服务器 / 暂无 / 未确定”及非敏感环境问题；`finalize_project.py --deploy-target …` 生成仅本机的 `deploy/target.local.env`（被 git 与 Docker 构建上下文忽略），仓库只保留占位示例，拒绝明显密钥/令牌正文与非法字段，不新增部署技能，不实际连接服务器。
- 派生项目文档改为从根活文档原地派生：`finalize_project.py` 删除模板专用区块、替换少量项目区块并注入访谈定位、部署状态、项目分支与初始化待办，不再为 12 份共享文档维护整篇副本；生成物仍明确自己的 `main`、八步工作流及归档后自动发布，系统部署不随发布脚本执行。`assets/` 从 19 个模板、约 1063 行收缩为 7 个新项目记录与设计骨架、约 285 行（releaseNotes、实现指南、测试报告、系统设计说明/页面/流程、示例归档说明），其余 12 个整篇模板删除。初始化时示例 SQL 改名为当前版本 `<slug>_v0.2.0.sql`，模板源历史 `mousse_v0.1.0.sql` 保持发布名不改。
- `deployment.md` 增补初始化访谈字段、私有目标档案、只读核查与范围确认、系统部署在全面审查之后/归档发布之前的阶段定位、备份/Redis 计数器恢复和真实部署取证边界；上线清单、测试策略、PR 模板、初始化技能及派生文档同步新顺序，CI 同步。

### 默认头像与资产

- 默认用户头像替换为用户提供的晚霞山居照片：从原照裁取暖色天空、山脊与屋舍剪影，输出 512×512 优化 JPEG（32,778 字节），去除全部 EXIF/GPS/XMP/ICC；仅头像为空或加载失败时回退，个人上传头像仍优先。用户向 `releaseNotes.ts` 追加 `0.2.0` 条目，保留 `0.1.0`。
- 删除无引用的上游历史收款码 `frontend/src/assets/images/pay.png`；保留实际引用的错误页图、品牌矢量与菜单图标选择器运行时动态可选的图标库。

### 验证与已知边界

- 人工复核：用户于 2026-12-26 表示复核完毕并发起版本收尾；按 `AGENTS.md` 视为人工复核确认通过，未代填用户未逐项声明的主观观察。
- 最终冻结验证：四处版本与 `.template-version` 对齐 `0.2.0`；后端 `mvn -B -ntp clean package` **BUILD SUCCESS**，9 + 6 + 25 = **40 单测**，0 failures/errors/skipped，`ruoyi-admin.jar` **87,801,319 字节**；前端 lint exit 0（**0 error / 247 warning**，上限 252）、typecheck **169/169**、`build:prod` exit 0（`dist` **295 个文件**，头像构建产物与源 SHA-256 一致）；静态契约 **5/5**，版本标注、CSV、文档钩子自测 **18 项**与 Python 编译通过；模板快速自测 **198 项**、完整 `--with-build` **205 项**通过（含生成物真实 Maven/npm 构建、生成文档与唯一真源/分支清理断言）；真实 HTTP E2E 在一次性隔离 MySQL 8.0.43 / Redis 上 **2/2 场景、47 项断言**通过；Compose 仅配置渲染通过。
- 系统部署阶段结论：模板源没有已确认的服务器目标，本机无 `deploy/target.local.env`，本版**未部署到服务器**，未连接或操作任何真实服务器；本地复核实例、真库 E2E 与 `compose config` 均不等于部署。Docker 守护进程不可用，四容器实际构建与 Nginx 部署未执行。
- 已知边界：原生 ESLint 247 warning 与 vue-tsc 169 条存量仍按棘轮只降不升；Playwright/Cypress 未接入 CI；示例工单真实 HTTP 回归由模板源与 CI 覆盖，派生项目从空清单开始登记自己的场景。完整命令、产物、人工复核确认与远端 CI 记录见 [`doc/history-version/test-report/v0.2.0-test-report.md`](doc/history-version/test-report/v0.2.0-test-report.md) 与 [`implementation-guide`](doc/history-version/implementation-guide/v0.2.0-implementation-guide.md)。

## [0.1.0] - 2026-12-26

慕斯首个版本：可运行的通用后台基座，以及一套让后续业务能直接接入的视觉规范、开发工作流和测试门禁。用户已完成人工复核，版本冻结并按发布前检查收口。

### 新增与变更

- **后台基座**：保留若依原生用户、角色、菜单、部门、岗位、字典、参数、通知公告及已读、操作/登录日志、在线用户、定时任务、数据与服务监控；下线表单构建、代码生成、系统接口及对应菜单、数据表与无用参数。连接、签名与上传路径全部由环境变量注入，仓库只保留通用占位值。
- **外观与体验**：原创慕斯品牌图标、加载波纹、叠放卡片空态与中性登录背景；五套皮肤「经典、琥珀、青岚、绯霞、靛蓝」均支持亮色与暗色，外观可跟随系统并记住本机选择；统一管理页报头、筛选带与卡片式表格；登录/注册为居中简洁单卡；欢迎首页提供可个人配置的快捷入口，顶栏提供操作指南、菜单搜索、公告已读、锁屏、个人中心与精简的主题更新日志。
- **默认设计规则**：登录凭据统一为工号 `employeeId`，界面按「昵称+工号」展示、顶栏头像旁只显示昵称；新增用户未填工号时在事务内从 `sys_employee_sequence` 行锁顺序分配，显式 `Bnnnn` 工号推进序列且历史工号不复用；全站时间/日期/人员列支持升降序，人员按拼音排序，重置筛选清除排序；用户管理增加科室与角色叠加筛选，导出沿用条件。
- **示例工单**：独立 `backend/ruoyi-demo` 与前端 `views/demo/ticket`，演示三角色数据范围、提交/编辑/取消/受理/驳回/完成与时间线、表单校验、防重复提交和并发受理冲突刷新；它是接入示范，不是业务复杂度目标。
- **模板初始化与部署**：`project-init` 两阶段完成品牌替换、项目文档与待办骨架生成、示例模块/操作指南/模板入口清理，生成项目不继承模板自身版本归档；提供清洗后的原生基线与示例增量 SQL、幂等重建说明、四服务 Compose、环境变量占位与 Nginx 上传边界。

### 工程治理与测试

- **文档与工作流**：`AGENTS.md` 固化需求四件套、Task 闭环、人工复核硬门禁、DoD 与安全红线；系统设计、开发、测试、部署、回归与上线检查文档随项目保留，新项目收尾后生成自己的文档骨架。
- **后端**：共 40 个 JUnit 5 单测（`ruoyi-common` 9、`ruoyi-system` 6、`ruoyi-demo` 25），覆盖工号格式与展示、排序白名单与拼音、原生用户新增的自动分配/显式推进/失败拒绝、示例工单策略与服务；CI 运行全量测试、打包与 JaCoCo 覆盖率汇总。
- **前端与静态契约**：ESLint、vue-tsc 均设只降不升的棘轮；五项静态契约守护版本四源、SQL 边界、权限四方、设计系统/人员/排序口径与 Vue 模板结构；仓库钩子守护文档 CSV 与演进标注。
- **真实服务与生成物验证**：`e2e/native_baseline_lifecycle.py` 在专用 MySQL 上以 28 项 HTTP 断言验证自动工号、显式推进、排序、科室子树与角色叠加；`demo_ticket_lifecycle.py` 以 19 项断言验证示例工单主链、越权、终态与并发。两者登记为 `local-e2e` CI job。`check_template.py --with-build` 在收尾后的独立临时项目中真实执行 `mvn package`、`npm ci`、ESLint、类型门禁与生产构建；首次启用时发现并修复了初始化收尾未移除 `ruoyi-admin/pom.xml` 中示例模块依赖、导致生成项目无法构建的缺陷。

### 验证与已知边界

- 最终实测：后端 40 单测与 `clean package` 通过；前端 lint 0 error / 247 warning（上限 252）、typecheck 169/169、生产构建 295 个产物；五项静态契约、文档钩子与钩子自测通过；模板自测 158 项（含生成物完整构建）通过；隔离 MySQL/Redis 上本地 E2E 2/2 场景、47 项断言通过；Compose 配置渲染通过；修正工作流触发器后 GitHub Actions run `51912564219` 六个 job 全部通过（含模板生成物真实构建与真库 HTTP 回归）。
- 人工复核：用户于 2026-12-26 完成并确认。未以自动化替代人工视觉、键盘或真实部署验收。
- 保留边界：原生页面与组件的类型/告警存量债务继续按棘轮收敛；JUnit Testcontainers 形式的 Mapper 集成尚未引入，真库行为由 CI HTTP 场景覆盖；浏览器自动化与四容器实跑仍待补齐。详见 `doc/history-version/implementation-guide/v0.1.0-implementation-guide.md` 与 `doc/history-version/test-report/v0.1.0-test-report.md`。
