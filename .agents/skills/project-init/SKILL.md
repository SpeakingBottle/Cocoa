---
name: project-init
description: "Use when creating a new project from the Mousse admin template — 从慕斯模板新建项目 / 初始化后台项目 / 更换默认品牌并生成项目专属文档 / 收尾清理模板入口 / 确定新项目交付面。只用于首次初始化，不用于慕斯模板或已完成收尾项目的版本开发。"
---

# Project Init —— 从慕斯模板派生新后台项目

慕斯是可直接运行的后台管理领域模板。派生新项目时，本技能用两个受版本控制的脚本完成初始化：

1. `init_project.py`：机械、可复核地更换品牌、版权、年份、路径与**访谈确认的项目起始版本**并重置 CHANGELOG；示例 SQL 同步改为项目起始版本文件 `<slug>_v<起始版本>.sql`；写入一次性收尾状态。起始版本必须由 `--version` 显式传入，不会沿用模板版本。
2. `finalize_project.py`：按访谈得到的项目定位、部署目标对根文档原地派生（共享说明、治理与部署文档从根文件同源改写，仅少量项目记录与设计骨架从 assets 模板生成），写入部署口径、私有目标档案与设计待办；清理示例模块（前后端、SQL、本地场景与类型出口，含示例角色与示例人员）与一切模板入口/模板专用 CI；**保留操作指南功能**（独立页、顶栏入口、路由与通用章节），仅移除与示例模块配套的示例工单章节；不生成独立债务文件；过滤生成基线，只保留超级管理员 `B0001`、`admin` 角色与根部门并把默认工号序列归位到 `B0002`；首页保留并随品牌改名；生成项目以 `main` 为集成分支；写入前做完整残留预检。

两个脚本都支持预检，只有 `--apply` 才写入。模板自身继续以慕斯迭代，不在自身运行本技能。

## 边界

- **做**：访谈项目身份、部署目标与保留范围；替换默认品牌和用户可见文案；原地派生 README/AGENTS/开发与测试等共享文档并替换身份与访谈区块，生成用户更新说明/实现与测试骨架；按访谈生成本机私有部署目标档案并同步 deployment.md 口径；归档示例设计、建立正式设计待办；把项目集成分支落为 `main`；验证并清理模板入口。
- **不做**：改技术栈、生成真实业务需求与数据字典内容、重写业务模块、修改若依原生包名或模板自身；不伪造原创品牌美术；不新增部署技能、不实际连接服务器、不购买/配置云资源、不代填任何密钥。示例模块固定清理，不提供保留选项；操作指南固定保留，通用章节随项目交付。
- **不替用户决定**：新项目名称、定位、版权人、起始版本号、是否有服务器及真实部署目标；不编造需求、环境信息、测试结果或用户确认。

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
- **项目起始版本号**（`--version`，必填）：必须明确询问用户“新项目从哪个版本号开始”，不提供“沿用模板版本”的默认值，也不替用户决定。用户可自然地说出 `1.0`、`1.0.0`、`v1.0.0` 或 `v1.0.0-beta.1` 等常见写法，脚本会自动去掉前导 `v/V`、把缺省的小版本/修订号补为 0，并把规范化后的三段式版本写入后端 Maven 版本、前端 `package.json`/`package-lock.json` 根版本、`settings.ts`、当前用户更新说明、运行配置与 Compose 镜像标签，同时决定示例 SQL、实现指南与测试报告的版本文件名；模板自身版本只作为 CHANGELOG 溯源，不再出现在新项目产品元数据中。只有无法理解为版本的输入（如 `abc`、`1.0.0.0`）才提示重新输入。
- 初始版本日期（`--release-date`，默认当天），用于用户更新说明与测试报告骨架。
- 项目形态默认沿用若依前后端分离的后台管理 Web 应用；若团队要改变形态，另开设计，不在初始化中改技术栈。

### 第二批：部署目标与运行环境（写入本机私有档案）

先问用户当前是否有可用服务器部署本项目，允许回答“有 / 暂无，仅本地开发 / 尚未确定”，不逼用户当场购买或提供凭据。

- **暂无或未确定**：分别对应 `--deploy-target none` / `undecided`，只记录事实与待办，不追问虚构的服务器信息。两者都会在本机生成 `deploy/target.local.env` 并标明未部署。
- **已有服务器且用户愿意提供**：一次询问下列非敏感信息，不知道的可留空/unknown，后续只读核查再补：
  - 可访问主机名或 IP、SSH 端口（默认 22）、SSH 用户、本机私钥文件路径引用（只收路径，不收私钥内容）；云厂商/机房可选。
  - OS/发行版、CPU 架构、核数、内存 MB、可用磁盘 GB。
  - 是否已安装可用 Docker 与 Compose，采用哪种运行时（`docker-compose` / `docker-no-compose` / `none` / `unknown`），以及期望部署目录（如 `/opt/<slug>`）。
  - 是否已有 MySQL/Redis（当前四服务 Compose 自带独立实例，不自动复用宿主机中间件）、域名或公开访问 URL、计划使用的主机 HTTP/HTTPS 端口、TLS 由已有反代/宿主机代理/ACME/暂不启用中的哪种负责、维护窗口、备份目录与负责人。
- **绝不询问或记录**：登录密码、私钥/证书正文、Token、云 AK/SK、数据库口令、`.env` 内容、真实客户或员工个人信息。不要把这些内容粘贴到对话、命令参数或目标档案；用户主动提供也拒绝落盘。目标档案只放本机、不入库、不进镜像，字段与操作以 `doc/system-develop/deployment.md` 为准。
- 复述部署口径时说明：“记录的是非敏感目标清单，不代表已经部署或验证；真实部署在全面审查通过后紧接的系统部署阶段，按部署手册另做只读核查与范围确认；没有目标时该阶段如实记录未部署。完整阶段顺序与发布规则以生成的 `AGENTS.md` 为准。”当前不新增或调用独立部署技能，不执行 SSH。

### 第三批：保留范围与后续资产

- 示例模块固定由收尾器清理：`ruoyi-demo` 前后端、父 POM 模块与依赖管理登记、启动模块 `ruoyi-admin/pom.xml` 的示例依赖、示例增量 SQL、`e2e/demo_ticket_lifecycle.py` 与 `e2e/native_baseline_lifecycle.py` 本地场景全部移除，原四份设计归档到 `doc/examples/demo-ticket/` 仅作历史参考；`finalize_project.py` 的 `sanitize_baseline_sql` 还会过滤 `backend/sql/ry_20260417.sql` 的种子：删除除 `user_id=1/B0001` 外的示例用户、除 `role_id=1/admin` 外的普通及示例角色、除 `dept_id=100` 外的示例部门及非管理员绑定/授权；基线没有额外种子时保持原文，注入示例行时会被清除，序列归位到 `next_value=2`。这是对生成项目脚本的清理，不连接或修改任何已存在的数据库实例；**操作指南与首页保留**：顶栏入口、`/guide` 独立页面与路由不变，通用操作章节继续可用，团队后续按项目业务修订。收尾器只删除与示例模块配套的 `frontend/src/views/guide/demo.ts` 与 `content.ts` 中的示例工单章节引用；若未来新增示例相关章节，必须同步维护该清理逻辑。
- 新项目是否保留中文单语？模板现有文档为中文；如需英文 README 另行新增，不机械翻译归档。
- 原创品牌资产的安排：由团队提供 Logo、favicon、装饰徽记、皮肤/登录背景、加载与空态素材的时间与责任人；收尾前没有原创素材时如实登记为占位待办。

访谈后复述“新项目是什么、默认品牌换什么、从哪个版本号开始、生成哪些文档、服务器/部署目标如何记录、示例模块清理后交付面是什么（通用操作指南保留）、项目以 `main` 为集成分支、下一步做什么”，请用户确认。

## 阶段 2：初始化方案

输出清单等待确认。两阶段脚本的职责边界如下：

| 对象 | 动作 | 说明 |
|---|---|---|
| 产品源码、配置、前端文案、部署名、保留的技能/钩子说明 | `init_project.py` | 慕斯→中文名；Mousse→英文名；MOUSSE→大写；mousse→slug；替换版权人与年份；CHANGELOG 除外 |
| 品牌文件/路径 | 同上 | 含 `Mousse*` 组件目录、`mousseLoading.ts`、`login-mousse.svg`、`mousse_v0.1.0.sql` 及全部引用 |
| `CHANGELOG.md` | 同上重置，收尾时追加 | 新项目 `[未发布]` 初始条目，保留“基于慕斯模板初始化”的溯源；不继承慕斯自身版本日志 |
| `.template-version`、`.template-manifest.json` | `init_project.py --apply` 移除，`.init-state.json` 供收尾 | 状态分别保存项目身份与起始版本、模板真实版本，随 `project-init` 目录在收尾时删除 |
| `README.md`、`AGENTS.md` | `finalize_project.py` 在原地派生共享初稿 | 填入定位、技术栈、启动命令、治理与人工复核；`AGENTS.md` 是唯一文档导航与工作流真源，项目自己的 `main` 分支、部署访谈口径与定位由 finalize 注入；README 只保留导航摘要，不复制八步流程、发布授权或分支清理命令；不是只改品牌名 |
| 首页与 `package.json` description | `finalize_project.py` 复核并改写 | 首页保留：欢迎块标题随品牌名替换、快捷入口默认项按当前账号真实可见菜单过滤；`package.json` description 使用访谈定位 |
| `frontend/src/config/releaseNotes.ts` | `finalize_project.py` 生成初稿 | 只描述初始化阶段已具备的能力，不声称已有原创品牌或正式业务 |
| `.github/PULL_REQUEST_TEMPLATE.md`、Issue 表单、`config.yml` | 前两者随根模板品牌替换并沿用通用口径，`config.yml` 模板外链删除 | 不再指向模板作者或模板仓库 |
| `e2e/README.md`、`doc/system-develop/*` | 从根文档原地派生并写入项目状态 | 删除模板专用/根仓库维护区块，替换部署访谈与分支等少量项目区块；不生成 `tech-debt.md` 或独立索引文件 |
| `deploy/target.local.env`、`deploy/target.local.env.example` | `finalize_project.py --apply` 生成私有档案；示例由品牌阶段更新 slug | 档案只保存在本机并被忽略，含 `DEPLOY_TARGET` 与访谈得到的非敏感值；仓库仅有示例；不存口令/私钥正文，不作为应用密钥配置，不实际部署 |
| `doc/vX.Y.Z-implementation-guide.md`、`doc/vX.Y.Z-test-report.md`（版本取自已确认的项目起始版本，不使用模板版本） | 覆盖为项目初始化骨架；`doc/history-version/` 清理为空目录 | 状态写明进行中/待实测，人工复核待用户确认；记录部署访谈状态与未部署事实，不继承模板交付历史或模板自身归档 |
| `doc/system-design/*` | 原四份移入 `doc/examples/demo-ticket/` 并加用途说明；正式目录生成待办骨架 | 两份 CSV 只有表头；README、页面与流程写清要确认的问题，不编造需求 |
| `frontend/src/assets/logo/*.svg`、`public/favicon.svg`、皮肤/登录背景、加载/空态 SVG | 不由脚本替换 | 机械改名不等于视觉换新；README「初始化待办」、AGENTS、实现指南与测试报告未覆盖边界登记为占位，待团队原创设计。默认头像为基座带入的照片，按项目品牌/版权需要可替换 |
| `.agents/skills/project-init/`、`.agents/hooks/check_template.py`、`.agents/hooks/README.md` 模板自测节、`.github/workflows/ci.yml` 的模板任务与旧入口检查 | `finalize_project.py --apply` 清理 | 一次性初始化资产不留在新项目；保留的技能、钩子、主体 CI 与文档钩子继续工作 |
| 示例模块（`backend/ruoyi-demo`、`frontend/src/views/demo`、`api/demo`、`types/api/demo`、父 POM 模块/依赖管理与启动模块示例依赖、示例增量 SQL、`e2e/demo_ticket_lifecycle.py`、`e2e/native_baseline_lifecycle.py`、`e2e/run.py` 本地场景登记） | `finalize_project.py --apply` 清理 | 后端单测与依赖随之移除；`sql_contract.py`、`permission_contract.py` 在无示例模块时只核对基线卫生；`doc/examples/demo-ticket/` 保留历史设计参考 |
| 操作指南（`frontend/src/views/guide`、顶栏入口、`/guide` 路由）与模板首页 | 两者保留；仅移除指南中的示例工单章节（`guide/demo.ts` 及其引用） | 通用操作章节随项目交付，新项目按自己的菜单、角色与业务流程继续修订；首页欢迎块与快捷入口继续可用，`utils/shortcut.ts` 保留 |

技术内部命名不要求更换：若依 Maven 子模块名与 `com.ruoyi` 基础包、设计令牌 `--ms-` / 类前缀 `ms-`、替换后的新品牌组件名可继续沿用。它们不是用户可见的默认文案。

## 阶段 3：执行

先完成访谈并确认。建议在独立副本/派生仓库中操作，且先完成两阶段脚本再手工定制生成文件，避免收尾锚点被提前改写。

1. **品牌阶段预检**（不加 `--apply` 不写入）：

   ```bash
   python .agents/skills/project-init/scripts/init_project.py --root . \
     --zh-name "杏子" --en-name Apricot --slug apricot --author "杏子项目组" --year 2026 \
     --version 0.1.0
   ```

2. 核对输出中的替换次数、组件目录、加载器、登录背景与 SQL 文件改名清单；确认后追加 `--apply`。脚本拒绝已初始化项目、非法标识或已存在目标路径，并在 `.agents/skills/project-init/.init-state.json` 记录状态。

3. **收尾阶段预检**（替换为访谈确认的定位、品牌语、日期与部署答案）。暂无服务器示例：

   ```bash
   python .agents/skills/project-init/scripts/finalize_project.py --root . \
     --summary "面向社区运营团队的活动筹备与协作后台" \
     --tagline "让每一次活动，都有清晰的流程与记录" \
     --release-date 2026-12-25 --deploy-target none
   ```

   已有服务器时把目标状态与服务信息作为参数追加，例如：

   ```bash
   python .agents/skills/project-init/scripts/finalize_project.py --root . \
     --summary "面向社区运营团队的活动筹备与协作后台" \
     --tagline "让每一次活动，都有清晰的流程与记录" --release-date 2026-12-25 \
     --deploy-target server --deploy-host 203.0.113.10 --deploy-ssh-user deploy \
     --deploy-domain example.com --deploy-runtime docker-compose --deploy-dir /opt/apricot
   ```

   示例地址取自文档保留网段，仅作演示；实际命令由访谈答案替换。`--deploy-target server` 时可选 `--deploy-host --deploy-ssh-port --deploy-ssh-user --deploy-ssh-key-ref --deploy-domain --deploy-runtime --deploy-dir`；`none`/`undecided` 不得同时提供这些字段。脚本拒绝含换行、私钥正文特征或明显令牌的参数；其余 OS/容量/公开 URL/备份可在只读核查后在本机档案补充。预检会构建完整内存计划、校验锚点并扫描生成后品牌/模板残留；不写入任何文件，包括私有目标档案。确认后追加 `--apply`，才执行归档移动、生成/更新、本机档案落盘、删除模板入口与状态；已有 `deploy/target.local.env` 时拒绝覆盖。

4. **项目集成分支切到 `main`**：派生仓库若本地当前仍在基座的维护分支（慕斯为 `admin-penal`）且尚无本项目自己的提交，使用 `git branch -m main` 改名；若已在 `main` 保持不动，其他分支/游离 HEAD 先与用户确认再建 `main`。这是项目自己的分支，不得向源模板仓库推送或改写其分支。`git branch --show-current` 应为 `main`，后续从 `main` 拉 `feature/vX.Y.Z` / `fix/vX.Y.Z`，按固定顺序完成人工复核、全面审查、系统部署、版本归档后，由发布流程自动合回 `main`。

5. 逐项审阅生成结果：README/AGENTS 的定位与部署访谈记录是否符合实际，用户更新说明是否只描述已具备能力，正式设计四件套确实还是待办，示例参考目录带说明，`deploy/target.local.env` 的状态与字段正确且 `git check-ignore` 确认不被跟踪。需要调整就在生成稿基础上改；不要回头重新运行已删除的初始化脚本。

6. 审阅 `deploy/` 与 `frontend/src/router/index.ts`：确认示例模块 SQL 挂载、Dockerfile 示例模块复制与类型出口已清理，`/guide` 路由、顶栏操作指南入口与通用章节仍保留且示例工单章节已移除；`backend/ruoyi-admin` 等原生模块保持原样，团队业务按 `system-design` 另立 Task。

7. 确认 `.gitignore` 仍只忽略缓存、构建物与私有环境文件，`.agents/skills/` 和 `.agents/hooks/` 的规则继续受版本控制；`.init-state.json` 已随技能目录移除；`deploy/target.local.env` 存在但被忽略，`doc/system-develop/tech-debt.md` 与额外索引文件不存在。

## 阶段 4：验证

```bash
# 除 CHANGELOG 的初始化溯源外，旧品牌应无残留；project-init/check_template 等模板机制名不应再出现
grep -R -n -I -E 'project-init|check_template|template-selftest|\.template-|init_project|finalize_project|init:drop|init:replace|慕斯|Mousse|MOUSSE|mousse|SpeakingBottle' \
  --exclude-dir=node_modules --exclude-dir=target --exclude-dir=dist --exclude-dir=.git --exclude-dir=__pycache__ \
  --exclude=CHANGELOG.md --exclude=package-lock.json .

python -B .agents/hooks/check_version_annotations.py .
python -B .agents/hooks/check_doc_tables.py .
python -B .agents/hooks/test_check_version_annotations.py
python e2e/run.py static -v          # 先在 frontend 安装依赖以运行 SFC 点检
git check-ignore -v deploy/target.local.env   # 仅派生项目：私有目标档案必须被忽略
git diff --check
```

- [ ] 收尾预检与 `--apply` 均成功；`.template-version`、模板清单、`project-init`、`check_template.py`、模板 Issue 配置与 `.init-state.json` 已移除；CI 主体任务仍在且不再引用模板入口；`doc/system-develop/tech-debt.md` 与额外索引文件不存在。
- [ ] `LICENSE`、页脚、README、AGENTS ①、releaseNotes 与 package 描述符合新项目定位与版权；用户文案只描述真实已具备能力；`AGENTS.md` 为唯一工作流真源并写明项目自己的 `main` 与人工复核硬门禁；README 只保留导航摘要；实际分支已切到 `main`。
- [ ] `doc/system-design/` 为待团队填写的骨架，`doc/examples/demo-ticket/` 明确为已移除示例工单的历史参考；实现指南/测试报告明确“待实测/待用户确认”，没有把自动生成写成验收通过。
- [ ] 部署访谈：README/AGENTS/实现指南/测试报告中的状态与回答一致；`deploy/target.local.env` 仅在本机且被忽略，仓库没有真实主机/密钥；未实际部署的项目明确写未部署，不新增部署技能或连接服务器。
- [ ] README「初始化待办」列明原创品牌资产仍为占位及责任人安排；默认头像来源/替换说明保留；品牌美术替换前不宣称完成视觉设计。
- [ ] 后端单测与打包、前端 lint/typecheck/build、`e2e/run.py static` 5 项、Python 静态契约与文档钩子通过；真库/浏览器/容器按回归清单实测后写入报告。示例模块已清理，首页与通用操作指南保留并在新品牌下可渲染。
- [ ] `git status` 只有预期改动，没有 `.env`、私有目标实际值、私钥、本机临时脚本或模板缓存；提交前由维护者审阅生成文案。

## 阶段 5：交接

1. 汇报新项目定位、两阶段脚本实际改动、部署访谈记录与未部署事实、验证结果、仍为占位的品牌美术与 README 待办。
2. 中文提交：`初始化：<项目名> 项目骨架`。初始化提交先保留本地，不提前 push；是否纳入后续版本发布由项目维护者按生成的 `AGENTS.md` 执行，具体流程、授权与分支清理以该文件为准，不涉及源模板仓库。
3. 下一步使用 `system-design` 为真实需求产出四件套与实现指南；后续按生成的 `AGENTS.md` 八步工作流执行，人工复核为硬门禁，部署与发布分别留证；本技能不复制其细目。

## 红线

- 不在慕斯模板源仓库运行初始化或收尾；不覆盖已初始化/已收尾项目，不手改 `.template-*` 绕过两阶段校验。
- 不把脚本自动改写的文案与加载图形声称为原创品牌设计；不继承模板版权人与许可作者。
- 不编造需求、业务数据、测试结果或用户确认；`--summary/--tagline` 必须来自访谈或用户确认。
- 初始化后不得保留可再次删除模板自身、误改其他项目或重新生成模板入口的脚本。
