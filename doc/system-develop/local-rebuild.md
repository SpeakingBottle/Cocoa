# 慕斯 本地重建手册（仅限可丢弃的开发库）

> 重建会清空目标库表与数据，属于不可逆操作。只对已确认本机可丢弃的库执行；先核对连接串、库名、备份需求与客户端所在实例，绝不把命令指向共享/测试/生产环境。本手册不提供自动备份、升级或组织初始化脚本。

## 1. 适用与前置

- 适用：第一次建本机开发库、从清洗后的基线重放、或本地临时验真后丢弃重来。
- 前置：MySQL 8.0+ 客户端；库名取当前 `application*.yml` / `DB_URL` 中的 `mousse`。字符集 `utf8mb4`，排序规则与部署基线一致。
- `backend/sql/` 以 `ry_20260417.sql` 与 `quartz.sql` 两份基线为基础；业务增量由项目按版本新增并验证，基线重建不依赖演示数据。

## 2. 重建步骤

1. 确认 `DB_URL`、主机、库名与当前环境都是本机可丢弃实例。库内有需要保留的内容先由维护者导出到仓库之外的安全位置；备份不入库。
2. 在已经确认可丢弃的本地开发库执行（尖括号占位替换为实际库名）：

   ```sql
   DROP DATABASE IF EXISTS `<LOCAL_DEV_DB>`;
   CREATE DATABASE `<LOCAL_DEV_DB>` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
   ```

3. 在同一库按顺序执行两份基线（均使用 UTF-8 客户端）：

   ```bash
   mysql -uroot -p --default-character-set=utf8mb4 "mousse" < backend/sql/ry_20260417.sql
   mysql -uroot -p --default-character-set=utf8mb4 "mousse" < backend/sql/quartz.sql
   ```

   - `ry_20260417.sql`：清洗后的原生基线，只保留内置 `admin` 角色、管理员工号 `B0001`、根部门和工号序列表等通用结构，不含示例业务人员、额外角色或客户数据。
   - `quartz.sql`：Quartz 定时任务表。
   - 若团队已经编写业务增量，再单独挂载并按发布顺序执行；首次/重跑幂等与计数以项目自己的数据字典和测试报告为准。

4. 只读核对基线与序列：

   ```sql
   SELECT COUNT(*) AS table_count FROM information_schema.tables WHERE table_schema = DATABASE();
   SELECT employee_id, nick_name FROM sys_user ORDER BY employee_id;
   SELECT seq_name, next_value FROM sys_employee_sequence;
   ```

   初始化基线应只有一名内置管理员（登录后由管理员在界面创建真实业务工号与角色）；不把真实员工、口令或客户资料写进 SQL 脚本。
5. 启动后端与 Redis 后，用管理员登录并立即修改公开初始口令；只在本机或获授权的演示环境使用默认占位口令。新增用户的工号留空时由服务端顺序分配；工号创建后不可修改，编辑改为其他工号或清空均被拒绝。
6. 前端缓存旧字典时重新登录或按原生方式刷新，检查实际接口返回再判断脚本生效。

## 3. 使用 Compose 时的区别

- `deploy/docker-compose.yml` 只在 **首次建卷** 导入基线 SQL；已有命名卷不会自动重跑。修改 SQL 后要重建，先确认会清空卷内数据，仅限一次性本地环境并取得授权，再执行 `docker compose down -v` 后重新启动。
- 不要为了本地重来而给已发布脚本追加 DROP/TRUNCATE；结构变化写新的幂等增量、同步数据字典、部署挂载与测试。
- 若业务使用 Redis 计数器，备份/恢复演练须同时考虑数据库与 Redis 持久化，避免单独回滚造成编号冲突。

## 4. 排障

- 乱码：核对客户端 `--default-character-set=utf8mb4`、库/表字符集与 JDBC URL 参数。
- 重复菜单/字典/授权：检查业务增量是否按唯一语义与 `NOT EXISTS`/`ON DUPLICATE KEY` 幂等，不直接对共享库 `DELETE`。
- 建库或删库失败：先确认是否连接错误实例、是否有其它会话占用；不要对未确认的库执行强制删除。
- 登录后无业务菜单：确认工号已绑定正确角色、重新登录刷新权限缓存、菜单 `component` 与实际页面路径一致且授权 SQL 有行。
