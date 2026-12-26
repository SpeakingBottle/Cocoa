# 本地重建手册（仅限可丢弃的开发库）

> 重建会清空目标库表与数据，属于不可逆操作。只对已确认本机可丢弃的库执行；先确认连接串、库名和备份需求，不把命令指向共享/测试/生产环境。模板不提供自动备份、升级或组织初始化脚本。

## 1. 适用与前置

- 适用：本机第一次建开发库、需要从基线重放三份 SQL、或本地临时验真后丢弃重来。
- 前置：MySQL 8.0+ 客户端、仓库源码；库名为当前 `application*.yml` / `DB_URL` 指向的库（模板默认 `mousse`，初始化后为新项目 slug）。下文用 `<DB_NAME>` 作为占位，实际替换为已确认的本地库名，不直接复制尖括号。
- 字符集 `utf8mb4`，排序规则与部署基线一致即可；不要跨环境混用不同 collation 的库做比较。

## 2. 重建步骤

1. 确认目标：核对 `DB_URL`、客户端连接主机与本机环境，确认没有指向真实业务数据。若库内有需要保留的内容，先由维护者自行导出到仓库之外的安全位置；仓库不保存备份。
2. 在专用 MySQL 实例上重建空库。以下命令只对本地可丢弃库使用；如只需保留原库，可新建另一个库名并改 `DB_URL` 指向它。

   ```sql
   DROP DATABASE IF EXISTS `<DB_NAME>`;
   CREATE DATABASE `<DB_NAME>` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
   ```

3. 按顺序执行脚本（模板源增量文件名为 `mousse_v0.1.0.sql`，初始化后为 `<slug>_v0.1.0.sql`；均使用 UTF-8 客户端）：

   ```bash
   mysql -uroot -p --default-character-set=utf8mb4 "<DB_NAME>" < backend/sql/ry_20260417.sql
   mysql -uroot -p --default-character-set=utf8mb4 "<DB_NAME>" < backend/sql/quartz.sql
   mysql -uroot -p --default-character-set=utf8mb4 "<DB_NAME>" < backend/sql/mousse_v0.1.0.sql
   ```

   - `ry_20260417.sql`：若依原生基线，含原生系统表、`sys_notice_read`、工号序列表 `sys_employee_sequence` 与唯一约束 `uk_employee_id`；只内置 `admin` 角色及管理员工号 `B0001`（昵称「慕斯」），不再包含 `common` 普通角色、额外菜单授权、演示人员、部门树、岗位、公告或业务数据。
   - `quartz.sql`：Quartz 原生表。
   - 示例增量：`demo_ticket`、`demo_ticket_log`、四组字典、三角色、各角色一名内置人员（`B0002` 示例申请人、`B0003` 示例处理人、`B0004` 示例主管）、固定菜单 2000–2008 与授权；按工号幂等插入并绑定角色，初始口令仅复用基线公开占位散列，不写口令明文或真实资料。

4. 再执行一次示例增量，验证幂等：

   ```bash
   mysql -uroot -p --default-character-set=utf8mb4 "<DB_NAME>" < backend/sql/mousse_v0.1.0.sql
   ```

5. 只读核对参考 SQL：

   ```sql
   SELECT COUNT(*) AS table_count FROM information_schema.tables WHERE table_schema = DATABASE();
   SELECT dict_type, COUNT(*) FROM sys_dict_data WHERE dict_type LIKE 'demo_ticket_%' AND del_flag = '0' GROUP BY dict_type ORDER BY dict_type;
   SELECT r.role_key, COUNT(*) AS grants FROM sys_role_menu rm JOIN sys_role r ON r.role_id = rm.role_id WHERE r.role_key LIKE 'demo_%' GROUP BY r.role_key ORDER BY r.role_key;
   SELECT r.role_key, COUNT(*) AS duplicate_grants FROM (SELECT role_id, menu_id, COUNT(*) c FROM sys_role_menu GROUP BY role_id, menu_id HAVING c > 1) d JOIN sys_role r ON r.role_id = d.role_id GROUP BY r.role_key;
   SELECT employee_id, nick_name FROM sys_user ORDER BY employee_id;
   SELECT seq_name, next_value FROM sys_employee_sequence;
   ```

   模板 0.1.0 当前参考：含工号序列表共 32 张（基线已移除代码生成表）；字典数量 `demo_ticket_action=5`、`demo_ticket_priority=4`、`demo_ticket_status=5`、`demo_ticket_type=4`；授权 `demo_handler=5`、`demo_manager=4`、`demo_requester=6`；重复授权、重复人员或重复角色绑定均应为 0 行；`sys_role` 只有 `admin/demo_manager/demo_handler/demo_requester` 四种角色，无 `common`；`sys_user` 恰为 `B0001` 慕斯（admin）、`B0002` 示例申请人（demo_requester）、`B0003` 示例处理人（demo_handler）、`B0004` 示例主管（demo_manager），序列表 `next_value=5`。若修改了 SQL，以数据字典和脚本实际断言为准并更新测试报告。

6. 启动后端与 Redis 后，可直接用内置 `B0001`–`B0004` 体验管理员与三个示例角色，初始口令沿用上游公开默认值，首次登录后立即修改，只用于本地/演示环境并应替换。新增用户时工号留空，由服务端从 `B0005` 起顺序分配；也可在「系统管理 → 用户管理」绑定角色或维护昵称。
7. 如前端缓存了旧字典，重新登录或按原生方式刷新缓存；检查实际接口返回后再判断脚本是否生效。

## 3. 使用 Compose 时的区别

- `deploy/docker-compose.yml` 的 MySQL 挂载 `backend/sql` 作为首次建卷初始化目录；**已有命名卷不会自动重跑脚本**。更新 SQL 后要重新初始化，必须先明确会清空卷内数据，仅限一次性本地环境并取得授权，再执行 `docker compose down -v` 后重新 `up -d --build`。
- 不要为了本地方便修改已发布版本脚本或添加 DROP 清理；结构演进走新的幂等增量并同步文档与挂载。

## 4. 排障

- 乱码：检查客户端 `--default-character-set=utf8mb4`、数据库/表字符集与 JDBC URL 参数，不靠改文档绕过。
- 增量重跑重复授权或字典：先查对应 `NOT EXISTS`/`ON DUPLICATE KEY` 条件与实际库旧数据，不直接 `DELETE` 清理。
- 登录后无示例菜单：确认工号已绑定示例角色、管理员重新登录刷新权限缓存、菜单 `component` 为 `demo/ticket/index` 且角色授权 SQL 有行。
- 重建前无法删库：先确认没有其它会话占用、连接指向正确实例；不得对非本地确认库执行强制删除。
