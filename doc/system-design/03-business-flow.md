# 慕斯 业务流程与功能设计

> 本文件描述慕斯模板中**示例工单**的完整业务流程（演示后台系统常见的流转 + 多角色数据权限），以及模板保留的通用功能口径与接口契约。字段定义以 `01-data-dictionary.csv` 为准，权限矩阵以 `04-permission-matrix.csv` 为准。

## 1. 参与角色

| 角色键 | 名称 | 来源 | 职责与边界 |
|---|---|---|---|
| `admin` | 超级管理员 | 若依原生内置角色 | 拥有全部权限（若依通配权限），可执行示例模块全部动作；数据范围为全部；不因其超级权限绕过状态机规则 |
| `demo_manager` | 示例主管 | 模板示例种子角色 | 查看全部示例工单；驳回待受理工单并填写原因；不创建、不受理、不完成 |
| `demo_handler` | 示例处理人 | 模板示例种子角色 | 查看待受理池与指派给自己的工单；受理待受理工单（受理人记为自己）；完成自己处理中的工单；不创建、不编辑、不驳回、不取消 |
| `demo_requester` | 示例申请人 | 模板示例种子角色 | 创建并提交工单；查看仅属于自己的工单；编辑、取消自己名下仍待受理的工单；不受理、不驳回、不完成 |

- 角色与菜单/按钮授权是示例模块初始化 SQL 的种子数据，均按 `role_key` 与菜单 `perms` 定位，不写死自增 id。
- 示例模块不引入部门数据权限（`@DataScope` 的部门维度），数据范围由示例工单服务按"本人 / 待受理池+本人 / 全部"显式过滤，作为自定义数据范围的示范。

## 2. 主流程

```mermaid
flowchart TD
  subgraph R1[示例申请人 demo_requester]
    A([填写工单并提交]) --> B[待受理 pending]
    B -.->|编辑本人待受理工单<br/>不改变状态、不写流转记录| B
    B -->|取消：备注选填| C([已取消 cancelled])
  end

  subgraph R2[示例处理人 demo_handler]
    B -->|受理：受理人记为当前用户| D[处理中 processing]
    D -->|完成：仅受理人本人<br/>备注选填| E([已完成 completed])
  end

  subgraph R3[示例主管 demo_manager]
    B -->|驳回：必须填写原因| F([已驳回 rejected])
  end

  G[超级管理员 admin] -.->|可执行以上任一动作<br/>仍受状态规则约束| B
```

实线表示实际流转；虚线为用户交互或管理员能力说明。终态 `已完成`、`已驳回`、`已取消` 没有出边。

## 3. 状态与迁移表

### 3.1 状态定义

| 状态值 | 名称 | 类型 | 进入条件 | 可执行动作 | 退出结果 |
|---|---|---|---|---|---|
| `pending` | 待受理 | 初始态 | 申请人提交工单（`submit`） | 编辑（不改状态）、取消、受理、驳回 | 取消→`cancelled`；受理→`processing`；驳回→`rejected` |
| `processing` | 处理中 | 中间态 | 处理人对 `pending` 工单执行受理（`accept`） | 完成（仅受理人本人） | 完成→`completed` |
| `completed` | 已完成 | 终态 | 受理人本人对 `processing` 执行 `complete` | 无 | — |
| `rejected` | 已驳回 | 终态 | 主管对 `pending` 执行 `reject` | 无 | — |
| `cancelled` | 已取消 | 终态 | 申请人本人对 `pending` 执行 `cancel` | 无 | — |

### 3.2 动作迁移表

| 当前状态 | 动作 | 执行角色与条件 | 下一状态 | `handler_id` 变化 | 日志（`action` / `from_status` / `to_status`） | 备注 |
|---|---|---|---|---|---|---|
| 无（新建） | `submit` 提交 | 示例申请人或管理员，有 `demo:ticket:add` | `pending` | 保持 NULL | `submit` / NULL / `pending` | 备注不写入；同一事务生成编号、主表、首条日志 |
| `pending` | 编辑（非流转动作） | 仅申请人本人，有 `demo:ticket:edit` | 不变 | 不变 | 不写日志 | 仅改标题、优先级、期望日期、描述；类型不可改；刷新 `update_by/update_time` |
| `pending` | `cancel` 取消 | 仅申请人本人（或管理员），有 `demo:ticket:cancel` | `cancelled` | 不变（仍 NULL） | `cancel` / `pending` / `cancelled` | 备注选填 0–500 字，有则写入日志 `remark` |
| `pending` | `accept` 受理 | 示例处理人或管理员，有 `demo:ticket:accept` | `processing` | 置为当前操作人 ID | `accept` / `pending` / `processing` | 备注不写入；同一处理人不能重复受理同一单（状态已变即冲突） |
| `pending` | `reject` 驳回 | 示例主管或管理员，有 `demo:ticket:reject` | `rejected` | 保持 NULL | `reject` / `pending` / `rejected` | 原因必填 1–500 字，写入 `remark` |
| `processing` | `complete` 完成 | 示例处理人且为工单 `handler_id` 本人，或超级管理员（可代办），有 `demo:ticket:complete` | `completed` | 不变 | `complete` / `processing` / `completed` | 完成说明选填 0–500 字，有则写入 `remark` |
| 终态 | 任意动作 | 一律拒绝 | — | — | 不写入 | 返回状态冲突 |

> `admin` 在权限矩阵中拥有全部权限标识，但状态与归属规则同样生效：**编辑**严格限申请人本人（`applicant_id = 当前用户 ID`），管理员身份不放宽——管理员自己创建的待受理工单本人即申请人、可以编辑，对他人申请的工单不显示编辑入口且后端拒绝；**取消**允许申请人本人或超级管理员；**受理、驳回、完成**管理员可对任意符合状态的工单执行，其中"完成"管理员可代办、不要求是 `handler_id` 本人。

## 4. 功能规则

### 4.1 提交工单

- 输入：标题、工单类型、优先级、期望完成日期（选填）、问题描述；申请人、编号、状态、时间均由服务端生成。
- 校验：标题去首尾空白后 1–120 字符；类型属于 `demo_ticket_type`；优先级属于 `demo_ticket_priority`；描述去首尾空白后 1–2000 字符；期望日期若填不得早于服务器当天。
- 编号：`MT-yyyyMMdd-NNNN`。按服务器日期取 Redis 计数器 `mousse:demo:ticket:no:{yyyyMMdd}`（`INCR`，首次设置 48 小时过期），零填充 4 位；超过 9999 当日返回业务失败并提示；`uk_ticket_no` 唯一索引兜底，插入冲突时重试一次。
- 初始：`status=pending`、`handler_id=NULL`、`applicant_id=当前登录用户`、`create_by=当前登录工号`、`create_time=服务器当前时间`、`update_by=create_by`、`update_time=create_time`。
- 日志：同事务插入 `demo_ticket_log`（`action=submit`、`from_status=NULL`、`to_status=pending`、`operator_id=当前用户`、`remark=NULL`）。
- 输出：返回 `ticketId` 与 `ticketNo`；前端关闭弹窗并刷新列表到第一页。

### 4.2 编辑待受理工单

- 可编辑字段：`title`、`priority`、`expected_date`、`description`；`ticket_type` 在数据字典中定义"提交后不可修改"，请求体不接收该字段。
- 条件：当前用户是申请人本人（`applicant_id` 相等），管理员身份不放宽；管理员工号若无申请人归属不显示也不允许编辑入口，可在需修改时走取消后由申请人重新提交。后端同时校验：有权限标识、工单存在且在数据范围内、状态为 `pending`、`applicant_id = 当前用户`。
- 校验同提交；期望日期规则：新填或改动的日期不得早于当天，未修改的历史日期允许保留。
- 效果：更新可编辑字段、`update_by=当前工号`、`update_time=当前时间`；状态、`handler_id`、编号、申请人不变；**不写** `demo_ticket_log`。

### 4.3 取消工单

- 条件：有 `demo:ticket:cancel`；工单 `pending`；`applicant_id = 当前用户` 或当前用户具备超级管理员权限。
- 输入：`remark` 选填，去首尾空白后 ≤500 字；空则保存 NULL。
- 效果：`status` 条件更新 `pending → cancelled`；`update_by/update_time` 刷新；日志 `cancel / pending / cancelled`，`remark` 有值则写入；终态不可恢复。

### 4.4 受理工单

- 条件：有 `demo:ticket:accept`；工单 `pending`。
- 效果：`status → processing`、`handler_id = 当前用户 ID`、刷新更新审计；日志 `accept / pending / processing`、`remark=NULL`。
- 异常：工单已是 `processing` 或终态时返回状态冲突；已被他人先受理的并发请求只有第一个成功。

### 4.5 驳回工单

- 条件：有 `demo:ticket:reject`；工单 `pending`。
- 输入：`remark` 必填，去首尾空白后 1–500 字；为空或超长返回参数错误。
- 效果：`status → rejected`；`handler_id` 保持 NULL；日志 `reject / pending / rejected` + 原因写入 `remark`。

### 4.6 完成工单

- 条件：有 `demo:ticket:complete`；工单 `processing`；`handler_id = 当前用户 ID`。超级管理员可完成任意处理中的工单（种子数据中管理员不会成为 `handler_id`，此条为显式授权规则：管理员可代办完成）。
- 输入：`remark` 选填，去首尾空白后 ≤500 字。
- 效果：`status → completed`；`handler_id` 不变；日志 `complete / processing / completed` + 说明有值则写入 `remark`。

### 4.7 终态与不可变记录

- `completed`、`rejected`、`cancelled` 为终态：任何编辑、取消、受理、驳回、完成均返回 `409`，并提示当前状态不允许该操作。
- `demo_ticket_log` 只追加，不提供修改或删除接口；工单不提供删除接口，不设 `del_flag`；日志与工单同库同事务提交，任一步失败整体回滚。
- 关联用户仅以 ID 存储，列表/详情由后端关联 `sys_user` 返回 `applicantName`、`handlerName`、`operatorName`（按用户主键关联 `nick_name` 与 `employee_id`，以「昵称+工号」展示、缺项回退）；用户逻辑删除后历史记录仍保留，名称显示为空时前端回落"—"。

## 5. 数据可见范围

| 角色 | 列表可见范围 | 详情/日志可见 | 说明 |
|---|---|---|---|
| `admin` | 全部工单 | 全部 | 超管 |
| `demo_manager` | 全部示例工单 | 全部 | 可驳回待受理 |
| `demo_handler` | `status = 'pending'`（公共待受理池）或 `handler_id = 当前用户 ID` 的工单 | 同左 | 受理后自动进入本人"处理中"；完成后的本人工单仍可见 |
| `demo_requester` | `applicant_id = 当前用户 ID` 的工单 | 仅本人 | 仅看到自己的申请及流转状态 |
| 其他未配置角色 | 无 | 无 | 无 `demo:ticket:*` 权限，不展示菜单；基线不包含 `common` 普通角色，示例人员只使用三个 `demo_*` 角色 |

- 范围过滤在服务端完成，列表先拼数据范围条件再分页，返回总数是范围与筛选共同作用后的总数；不得先查全量再前端过滤。
- 详情、编辑、每个流转动作均在服务端重新读取工单并校验数据范围与归属：不存在返回 `404`；存在但不在范围返回 `403`。前端隐藏按钮只是体验优化，不作为安全边界。

## 6. 并发、事务与异常

1. **状态条件更新**：每个流转动作的 SQL 更新均带原状态条件与归属条件，例如受理 `update demo_ticket set status='processing', handler_id=#{uid}, ... where ticket_id=#{id} and status='pending'`；影响行数为 0 时抛出状态冲突 `409`，不写日志、不返回成功。
2. **同一事务**：状态更新 + 日志插入 + 必要的审计字段更新在同一个 `@Transactional` 方法内；日志插入失败整体回滚。
3. **重复提交**：前端按钮提交中禁用；后端状态条件天然幂等拒绝第二次相同动作（返回冲突）。提交创建接口不做幂等重放，重复请求按两次提交处理（编号不同），由前端按钮态与服务端限流/校验降低风险。
4. **编号生成失败**：Redis 异常或计数越界返回明确业务错误，不生成空编号、不插入工单。
5. **权限不足**：缺少权限标识由若依 Spring Security 返回 `403`；数据范围外由示例服务返回 `403`；不泄露工单内容。
6. **参数错误**：Bean Validation 或服务校验失败返回 `400` 与字段级消息；前端内联展示。
7. **未知异常**：沿用若依全局异常处理，记日志返回通用失败消息，不向前端抛出堆栈。

### 6.1 业务错误码约定（示例模块）

| code | 语义 | 典型消息 |
|---|---|---|
| 400 | 参数或业务校验失败 | 工单标题不能为空；驳回原因不能为空；期望完成日期不得早于今天 |
| 403 | 无权限或超出数据范围 | 无权访问该工单；仅受理人可完成该工单 |
| 404 | 工单不存在 | 工单不存在或已不可用 |
| 409 | 状态冲突 | 当前工单状态不允许该操作；工单状态已变更，请刷新后重试 |
| 500 | 系统异常 | 操作失败，请稍后重试 |

接口统一返回若依 `AjaxResult`（`code`、`msg`、`data`）或分页 `TableDataInfo`（`code`、`msg`、`rows`、`total`）。示例模块用独立 `DemoTicketException(code, message)` 表达业务错误，由示例模块的异常处理返回上述 code；未捕获异常仍由若依全局处理器兜底。

## 7. 接口契约（示例模块）

所有接口前缀为 `/demo/ticket`，除登录态外均需对应 `@PreAuthorize("@ss.hasPermi('...')")` 权限标识；请求与响应 JSON 字段采用 camelCase，日期 `yyyy-MM-dd`，时间 `yyyy-MM-dd HH:mm:ss`。

| 接口 | 方法 | 权限 | 入参 | 出参 | 错误 |
|---|---|---|---|---|---|
| `/demo/ticket/list` | GET | `demo:ticket:list` | Query：`pageNum`（默认1）、`pageSize`（默认10，最大100）、`ticketNo`、`title`、`ticketType`、`priority`、`status`、`beginDate`、`endDate`（后两者 `yyyy-MM-dd`，含当日） | `TableDataInfo`：`rows` 为工单摘要数组（见 7.1），`total` 为范围内筛选总数 | 401；403；400（日期格式/分页非法） |
| `/demo/ticket/{ticketId}` | GET | `demo:ticket:query` | 路径 `ticketId`（bigint） | `AjaxResult.data`：`DemoTicketDetailVo`（见 7.2） | 401；403 数据范围外；404；400 ID 非法 |
| `/demo/ticket` | POST | `demo:ticket:add` | Body：`title`、`ticketType`、`priority`、`expectedDate`（可空）、`description` | `AjaxResult.data`：`{ticketId, ticketNo}`，`msg=提交成功` | 400 参数/字典值非法/日期早于当天；409 并发冲突重试失败；500 编号生成失败 |
| `/demo/ticket/{ticketId}` | PUT | `demo:ticket:edit` | 路径 `ticketId`；Body：`title`、`priority`、`expectedDate`（可空）、`description`（不含 `ticketType`） | `AjaxResult`：`code=200`，`msg=修改成功`，`data=null` | 400；403 非本人或范围外；404；409 非待受理状态 |
| `/demo/ticket/{ticketId}/cancel` | POST | `demo:ticket:cancel` | 路径 `ticketId`；Body：`remark`（可空，≤500） | `AjaxResult`：`code=200`，`msg=已取消` | 400 备注超长；403 非申请人且非管理员或范围外；404；409 非待受理 |
| `/demo/ticket/{ticketId}/accept` | POST | `demo:ticket:accept` | 路径 `ticketId`；无请求体 | `AjaxResult`：`code=200`，`msg=已受理` | 403 缺权限或范围外；404；409 非待受理或已被受理 |
| `/demo/ticket/{ticketId}/reject` | POST | `demo:ticket:reject` | 路径 `ticketId`；Body：`remark`（必填，1–500） | `AjaxResult`：`code=200`，`msg=已驳回` | 400 原因为空/超长；403 缺权限或范围外；404；409 非待受理 |
| `/demo/ticket/{ticketId}/complete` | POST | `demo:ticket:complete` | 路径 `ticketId`；Body：`remark`（可空，≤500） | `AjaxResult`：`code=200`，`msg=已完成` | 400 备注超长；403 非受理人（管理员除外）或范围外；404；409 非处理中 |

### 7.1 `DemoTicketVo`（列表行与详情主字段共用）

`ticketId`(number/string 序列化防精度丢失)、`ticketNo`、`title`、`ticketType`、`priority`、`status`、`applicantId`、`applicantName`、`handlerId`（可空）、`handlerName`（可空）、`expectedDate`（可空）、`description`（仅详情接口返回全文；列表接口不返回或返回 null，减传输）、`createBy`、`createTime`、`updateBy`、`updateTime`。

### 7.2 `DemoTicketDetailVo`

`ticket`：`DemoTicketVo`（含 `description`）；`logs`：`DemoTicketLogVo[]`，每项含 `logId`、`action`、`fromStatus`（可空）、`toStatus`、`operatorId`、`operatorName`、`remark`（可空）、`createTime`，按 `logId` 升序。

### 7.3 字典取值来源

前端下拉与标签使用若依原生字典接口 `GET /system/dict/data/type/{dictType}`（免额外接口）：`demo_ticket_type`、`demo_ticket_priority`、`demo_ticket_status`、`demo_ticket_action`，取值与 `01-data-dictionary.csv` 一致。

## 8. 模板通用功能口径（非业务流程）

### 8.1 公告与已读

- 顶栏铃铛读取正常状态（`status='0'`）的 `sys_notice`，按公告 ID 倒序限量返回；点击某条公告详情时以 `(notice_id, user_id)` 幂等写入 `sys_notice_read`（首次时间保留）；"全部已读"对当前列出且未读的公告批量写入；未读数 = 正常公告总数 − 当前用户已读记录数（仅统计仍存在的正常公告）。
- 管理员在通知公告管理可查看某公告已读人员列表（按工号或昵称模糊搜索、部门、阅读时间；工号、昵称按拼音与阅读时间可排序）；删除公告时同步删除其已读记录，避免孤儿数据。普通用户只能看到与操作自己的已读状态。

### 8.2 登录、锁屏与退出

- 仅工号与密码登录（验证码/注册开关沿用若依系统配置）；不实现第三方登录、工作台入口、单点登录回调/换票/登出地址。退出登录只调用若依本地登出并清本地会话。
- 锁屏为前端本地会话锁定状态，解锁校验当前用户密码走若依原生接口；不参与业务权限。

### 8.3 主题与外观

- 外观模式三态、五套皮肤（经典+四种装饰）与明暗算法见 02 第 1、3 节；纯前端本地持久化，不需要后端接口与数据库表。切换皮肤经 `settingsStore.setSkin → applySkin → storeSkin → handleThemeStyle` 一步完成样式变量、主色与本机记忆更新；`applySkin` 同时更新 `link[rel="icon"]`，侧栏标识、登录/注册卡标识与浏览器标签页图标同源。
- 首页快捷入口为个人前端偏好：候选池来自当前工号可见的叶子路由；从未配置时展示默认入口，保存后（含空数组）以保存内容为准，恢复默认清除本机记录；按当前登录用户的数字主键 `userId` 存 `localStorage`（键 `ms-shortcut:<userId>`），不调用后端接口。
- 操作指南为登录后可见的静态隐藏路由 `/guide`，不套 Layout、不占菜单与权限码；顶栏入口新标签页打开，浏览器拦截时当前页跳转。
- 更新日志弹窗数据来自前端 `config/releaseNotes.ts`，展示其中维护的版本说明，并与 `settings.ts` 的当前版本一致；侧栏页脚只显示「系统版本 vX.Y.Z」。默认头像为晚霞照片，仅当用户头像为空或加载失败时回退，不覆盖已上传的个人头像。

### 8.4 列表排序与人员口径（默认设计规则）

- 适用范围：所有表格的时间列、日期列、人员列，含原生系统管理、监控日志、在线会话、示例工单、部门树表及弹窗/抽屉内表格；新增模块、字段与导出复用同一口径。耗时等既有数值排序保留。
- 前端：列声明 `sortable="custom"` 并绑定 `@sort-change`，通过 `useMousseTableSort` 维护 `orderByColumn/isAsc`；重置筛选调用 `resetSort()` 清除参数、本地排序与表头箭头。本地全集先排序再分页，不把当前页序号当全量顺序。
- 后端：Controller 用 `MousseSortUtils.startPage(Map<String,String>)`，白名单值仅为代码常量列或受控表达式；请求列不在白名单时按默认顺序返回，方向只归一为 `asc/desc`。人员姓名列使用 `COLLATE utf8mb4_zh_0900_as_cs` 按拼音排列，派生合并名、日志登录工号与在线显示名同样按此顺序；Redis 会话在内存用 `Collator(Locale.CHINA)`。
- 人员展示：字段统一称「工号」；引用型人员列返回并展示「昵称+工号」（无空格，例如「张三B0002」「慕斯B0001」）。`PersonNameUtils` 与 SQL 派生、前端 `formatPersonName/personDisplayName` 保持同一回退规则：缺昵称用工号、缺工号用昵称、二者相同不重复、皆空返回空串或占位符。需要同时管理两项资料的主数据表保留「工号」「昵称」两列。工号持久化列为 `employee_id`（`sys_user` 与登录历史 `sys_logininfor` 同名），Java/JSON 属性为 `employeeId`；用户自增主键仍是 `user_id`，`create_by/update_by/oper_name` 等审计字段保存工号值，不随列名改名。顶栏头像处仅显示昵称（trim 后为空显示「—」），不拼工号；首页问候、锁屏等其余引用仍为昵称+工号。

### 8.5 初始化与部署

- 数据库初始化：原生基线（`sys_*`、定时任务表、工号序列表 `sys_employee_sequence`，不含 `common` 普通角色、代码生成表与系统工具菜单）+ 慕斯示例模块增量（`demo_ticket`、`demo_ticket_log`、四组字典、示例角色及内置人员、示例菜单与按钮权限、角色菜单授权）。
- 种子 SQL 幂等：按 `role_key`、菜单 `perms`/固定 `menu_id` 区间定位，不写死 `sys_role_menu` 自增；重复执行不产生重复菜单、授权、内置人员或角色绑定；只写入合成的内置示例人员，不包含真实个人资料、组织或口令明文。
- 内置数据：基线根部门「慕斯科技」、唯一内置角色 `admin`、管理员工号 `B0001`（昵称「慕斯」）；示例增量预置 `B0002` 张三→`demo_requester`、`B0003` 李四→`demo_handler`、`B0004` 王五→`demo_manager`。模板不内置 `common` 普通角色；全部种子作者使用 `B0001`。内置人员初始口令散列沿用上游公开占位值，登录后不再默认弹改密提示，首次登录后应尽快自行修改；模板标识 `mousse` 不作为登录工号；`sys_config` 仅包含运行时实际读取的 7 项参数。
- 默认工号：新增用户未提供工号时，服务端在同一事务内锁定 `sys_employee_sequence` 的 `employee_id` 行并分配 `B0001`、`B0002`……下一个四位序号，超过 9999 自然扩展；内置人员占用至 `B0004`，所以新库的首个默认值为 `B0005`。`uk_employee_id` 唯一约束覆盖逻辑删除行，历史工号不复用；后台新增、自助注册与导入中显式指定 `Bnnnn` 工号时序列推进到其后，非 B 格式按显式自定义保留。工号是登录凭据与审计归属依据，创建后不可修改，编辑时不得清空；清空、改成他人已占用（含历史逻辑删除）工号均被拒绝。
- 项目初始化：品牌阶段替换名称/版权/路径；收尾阶段固定清理示例模块（前后端、POM、示例增量 SQL、本地 E2E 场景、类型出口、镜像与 Compose 引用），**首页与操作指南随新项目保留**：首页随品牌改名，操作指南保留顶栏入口、`/guide` 独立页面与通用章节，仅移除示例工单章节并把「个人中心与常见问题」顺延为第五章；系统更新日志 `releaseNotes.ts` 收尾为仅一个新的项目初始化条目，不保留模板历史、旧皮肤名称或模板入口；示例原始设计归档到 `doc/examples/demo-ticket/` 仅作历史参考。
- 部署：仅通用最小 Docker Compose（MySQL 8、Redis 7、后端、前端 Nginx 从源码构建），配置走环境变量；本仓库源码首启按挂载顺序加载两份基线 SQL 与示例模块增量 `mousse_v0.1.0.sql`，初始化收尾后的新项目只保留两份基线 SQL；不含离线包、升级、回滚、企业组织初始化、业务冒烟。
