-- ----------------------------------------------------------------------------
-- 慕斯（Mousse）v0.1.0 · 示例模块增量脚本
-- 适用数据库：MySQL 8.0+ / utf8mb4
-- 前置条件：已执行 ry_20260417.sql 与 quartz.sql。
-- 说明：
--   1. 仅创建示例工单所需结构与种子（2 张业务表、4 组字典、3 个示例角色及内置人员、菜单与授权）。
--   2. 不写入真实人员或口令明文；内置示例人员复用基线公开初始口令散列，不写入演示工单或额外组织。
--   3. 脚本可重复执行：使用 IF NOT EXISTS、NOT EXISTS 与固定 menu_id 2000-2008 定位。
--   4. 角色与授权按 role_key / perms / 固定菜单号关联，不依赖角色表自增 ID。
-- ----------------------------------------------------------------------------

SET NAMES utf8mb4;

-- ----------------------------------------------------------------------------
-- 1. 示例工单主表 demo_ticket
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS demo_ticket (
  ticket_id       bigint(20)     NOT NULL AUTO_INCREMENT             COMMENT '工单ID',
  ticket_no       varchar(32)    NOT NULL                            COMMENT '工单编号 MT-yyyyMMdd-NNNN',
  title           varchar(120)   NOT NULL                            COMMENT '工单标题',
  ticket_type     varchar(20)    NOT NULL                            COMMENT '工单类型（字典 demo_ticket_type）',
  priority        varchar(20)    NOT NULL DEFAULT 'medium'           COMMENT '优先级（字典 demo_ticket_priority）',
  status          varchar(20)    NOT NULL DEFAULT 'pending'          COMMENT '工单状态（字典 demo_ticket_status）',
  description     text           NOT NULL                            COMMENT '问题描述（应用层限制 1-2000 字符）',
  applicant_id    bigint(20)     NOT NULL                            COMMENT '申请人ID（sys_user.user_id）',
  handler_id      bigint(20)     DEFAULT NULL                        COMMENT '受理人ID（仅受理动作写入）',
  expected_date   date           DEFAULT NULL                        COMMENT '期望完成日期',
  create_by       varchar(64)    NOT NULL DEFAULT ''                 COMMENT '创建者（提交人登录账号）',
  create_time     datetime       NOT NULL DEFAULT CURRENT_TIMESTAMP  COMMENT '创建时间',
  update_by       varchar(64)    NOT NULL DEFAULT ''                 COMMENT '更新者（最近一次操作人登录账号）',
  update_time     datetime       DEFAULT NULL                        COMMENT '更新时间',
  PRIMARY KEY (ticket_id),
  UNIQUE KEY uk_ticket_no (ticket_no),
  KEY idx_applicant_status (applicant_id, status),
  KEY idx_handler_status (handler_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='示例工单表';

-- ----------------------------------------------------------------------------
-- 2. 示例工单流转日志 demo_ticket_log（只追加，不提供修改/删除）
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS demo_ticket_log (
  log_id          bigint(20)     NOT NULL AUTO_INCREMENT             COMMENT '记录ID',
  ticket_id       bigint(20)     NOT NULL                            COMMENT '工单ID（demo_ticket.ticket_id）',
  action          varchar(20)    NOT NULL                            COMMENT '动作编码（字典 demo_ticket_action）',
  from_status     varchar(20)    DEFAULT NULL                        COMMENT '变更前状态（submit 为 NULL）',
  to_status       varchar(20)    NOT NULL                            COMMENT '变更后状态（字典 demo_ticket_status）',
  operator_id     bigint(20)     NOT NULL                            COMMENT '操作人ID（sys_user.user_id）',
  remark          varchar(500)   DEFAULT NULL                        COMMENT '备注或原因',
  create_time     datetime       NOT NULL DEFAULT CURRENT_TIMESTAMP  COMMENT '操作时间',
  PRIMARY KEY (log_id),
  KEY idx_ticket_id (ticket_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='示例工单流转日志表';

-- ----------------------------------------------------------------------------
-- 3. 四组示例字典（sys_dict_type / sys_dict_data）
--    仅当 dict_type 不存在时写入，不占用固定自增 ID，兼容升级库。
-- ----------------------------------------------------------------------------
INSERT INTO sys_dict_type (dict_name, dict_type, status, create_by, create_time, update_by, update_time, remark)
SELECT '示例工单类型', 'demo_ticket_type', '0', 'B0001', sysdate(), '', NULL, '示例工单：提交时选择，提交后不可修改'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_type t WHERE t.dict_type = 'demo_ticket_type');

INSERT INTO sys_dict_type (dict_name, dict_type, status, create_by, create_time, update_by, update_time, remark)
SELECT '示例工单优先级', 'demo_ticket_priority', '0', 'B0001', sysdate(), '', NULL, '示例工单：待受理阶段可调整'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_type t WHERE t.dict_type = 'demo_ticket_priority');

INSERT INTO sys_dict_type (dict_name, dict_type, status, create_by, create_time, update_by, update_time, remark)
SELECT '示例工单状态', 'demo_ticket_status', '0', 'B0001', sysdate(), '', NULL, '示例工单：由流转动作驱动，不接受直接修改'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_type t WHERE t.dict_type = 'demo_ticket_status');

INSERT INTO sys_dict_type (dict_name, dict_type, status, create_by, create_time, update_by, update_time, remark)
SELECT '示例工单动作', 'demo_ticket_action', '0', 'B0001', sysdate(), '', NULL, '示例工单：流转时间线动作编码'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_type t WHERE t.dict_type = 'demo_ticket_action');

-- 类型：4 项
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 1, '咨询建议', 'consult', 'demo_ticket_type', '', 'info', 'N', '0', 'B0001', sysdate(), '', NULL, '示例工单类型：咨询建议'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_type' AND d.dict_value = 'consult');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 2, '故障报修', 'fault', 'demo_ticket_type', '', 'warning', 'N', '0', 'B0001', sysdate(), '', NULL, '示例工单类型：故障报修'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_type' AND d.dict_value = 'fault');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 3, '需求申请', 'request', 'demo_ticket_type', '', 'primary', 'N', '0', 'B0001', sysdate(), '', NULL, '示例工单类型：需求申请'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_type' AND d.dict_value = 'request');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 4, '其他', 'other', 'demo_ticket_type', '', 'info', 'N', '0', 'B0001', sysdate(), '', NULL, '示例工单类型：其他'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_type' AND d.dict_value = 'other');

-- 优先级：4 项，medium 为新建默认值
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 1, '低', 'low', 'demo_ticket_priority', '', 'info', 'N', '0', 'B0001', sysdate(), '', NULL, '示例工单优先级：低'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_priority' AND d.dict_value = 'low');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 2, '中', 'medium', 'demo_ticket_priority', '', 'primary', 'Y', '0', 'B0001', sysdate(), '', NULL, '示例工单优先级：中（默认）'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_priority' AND d.dict_value = 'medium');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 3, '高', 'high', 'demo_ticket_priority', '', 'warning', 'N', '0', 'B0001', sysdate(), '', NULL, '示例工单优先级：高'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_priority' AND d.dict_value = 'high');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 4, '紧急', 'urgent', 'demo_ticket_priority', '', 'danger', 'N', '0', 'B0001', sysdate(), '', NULL, '示例工单优先级：紧急'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_priority' AND d.dict_value = 'urgent');

-- 状态：5 项
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 1, '待受理', 'pending', 'demo_ticket_status', '', 'warning', 'Y', '0', 'B0001', sysdate(), '', NULL, '初始状态；仅 submit 进入'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_status' AND d.dict_value = 'pending');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 2, '处理中', 'processing', 'demo_ticket_status', '', 'primary', 'N', '0', 'B0001', sysdate(), '', NULL, '仅 accept 进入；可执行完成'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_status' AND d.dict_value = 'processing');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 3, '已完成', 'completed', 'demo_ticket_status', '', 'success', 'N', '0', 'B0001', sysdate(), '', NULL, '终态；仅 complete 进入'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_status' AND d.dict_value = 'completed');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 4, '已驳回', 'rejected', 'demo_ticket_status', '', 'danger', 'N', '0', 'B0001', sysdate(), '', NULL, '终态；仅 reject 进入'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_status' AND d.dict_value = 'rejected');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 5, '已取消', 'cancelled', 'demo_ticket_status', '', 'info', 'N', '0', 'B0001', sysdate(), '', NULL, '终态；仅 cancel 进入'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_status' AND d.dict_value = 'cancelled');

-- 动作：5 项
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 1, '提交', 'submit', 'demo_ticket_action', '', 'primary', 'N', '0', 'B0001', sysdate(), '', NULL, '无前态，目标 pending'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_action' AND d.dict_value = 'submit');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 2, '受理', 'accept', 'demo_ticket_action', '', 'primary', 'N', '0', 'B0001', sysdate(), '', NULL, 'pending → processing，写入受理人'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_action' AND d.dict_value = 'accept');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 3, '驳回', 'reject', 'demo_ticket_action', '', 'danger', 'N', '0', 'B0001', sysdate(), '', NULL, 'pending → rejected，原因必填'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_action' AND d.dict_value = 'reject');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 4, '完成', 'complete', 'demo_ticket_action', '', 'success', 'N', '0', 'B0001', sysdate(), '', NULL, 'processing → completed，仅受理人本人或管理员代办'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_action' AND d.dict_value = 'complete');
INSERT INTO sys_dict_data (dict_sort, dict_label, dict_value, dict_type, css_class, list_class, is_default, status, create_by, create_time, update_by, update_time, remark)
SELECT 5, '取消', 'cancel', 'demo_ticket_action', '', 'info', 'N', '0', 'B0001', sysdate(), '', NULL, 'pending → cancelled，仅申请人本人或管理员'
WHERE NOT EXISTS (SELECT 1 FROM sys_dict_data d WHERE d.dict_type = 'demo_ticket_action' AND d.dict_value = 'cancel');

-- ----------------------------------------------------------------------------
-- 4. 示例角色（角色定义；每个角色配一名内置示例人员，见第 7 节）
--    demo_manager   示例主管：全部数据；查看、查询、驳回
--    demo_handler   示例处理人：待受理池 + 本人受理的工单；查看、查询、受理、完成
--    demo_requester 示例申请人：仅本人申请；查看、查询、新建、编辑、取消
-- ----------------------------------------------------------------------------
INSERT INTO sys_role (role_name, role_key, role_sort, data_scope, menu_check_strictly, dept_check_strictly, status, del_flag, create_by, create_time, update_by, update_time, remark)
SELECT '示例主管', 'demo_manager', 3, '1', 1, 1, '0', '0', 'B0001', sysdate(), '', NULL, '示例模块：查看全部工单并驳回待受理工单'
WHERE NOT EXISTS (SELECT 1 FROM sys_role r WHERE r.role_key = 'demo_manager');

INSERT INTO sys_role (role_name, role_key, role_sort, data_scope, menu_check_strictly, dept_check_strictly, status, del_flag, create_by, create_time, update_by, update_time, remark)
SELECT '示例处理人', 'demo_handler', 4, '2', 1, 1, '0', '0', 'B0001', sysdate(), '', NULL, '示例模块：受理公共待受理池工单并完成本人处理中的工单'
WHERE NOT EXISTS (SELECT 1 FROM sys_role r WHERE r.role_key = 'demo_handler');

INSERT INTO sys_role (role_name, role_key, role_sort, data_scope, menu_check_strictly, dept_check_strictly, status, del_flag, create_by, create_time, update_by, update_time, remark)
SELECT '示例申请人', 'demo_requester', 5, '5', 1, 1, '0', '0', 'B0001', sysdate(), '', NULL, '示例模块：提交并管理仅属于自己的工单'
WHERE NOT EXISTS (SELECT 1 FROM sys_role r WHERE r.role_key = 'demo_requester');

-- ----------------------------------------------------------------------------
-- 5. 示例菜单、按钮与权限标识（固定 menu_id：2000-2008）
--    目录 2000 → 菜单 2001（demo:ticket:list）→ 7 个按钮 2002-2008。
--    总计 8 个权限标识：list/query/add/edit/cancel/accept/reject/complete。
-- ----------------------------------------------------------------------------
INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2000, '示例模块', 0, 1, 'demo', NULL, '', '', 1, 0, 'M', '0', '0', '', 'guide', 'B0001', sysdate(), '', NULL, '慕斯示例模块目录')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2001, '示例工单', 2000, 1, 'ticket', 'demo/ticket/index', '', '', 1, 0, 'C', '0', '0', 'demo:ticket:list', 'form', 'B0001', sysdate(), '', NULL, '示例工单菜单：列表与筛选')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2002, '工单查询', 2001, 1, '', '', '', '', 1, 0, 'F', '0', '0', 'demo:ticket:query', '#', 'B0001', sysdate(), '', NULL, '查看详情与流转记录')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2003, '工单新建', 2001, 2, '', '', '', '', 1, 0, 'F', '0', '0', 'demo:ticket:add', '#', 'B0001', sysdate(), '', NULL, '填写并提交工单')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2004, '工单编辑', 2001, 3, '', '', '', '', 1, 0, 'F', '0', '0', 'demo:ticket:edit', '#', 'B0001', sysdate(), '', NULL, '申请人编辑本人待受理工单')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2005, '工单取消', 2001, 4, '', '', '', '', 1, 0, 'F', '0', '0', 'demo:ticket:cancel', '#', 'B0001', sysdate(), '', NULL, '申请人或管理员取消待受理工单')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2006, '工单受理', 2001, 5, '', '', '', '', 1, 0, 'F', '0', '0', 'demo:ticket:accept', '#', 'B0001', sysdate(), '', NULL, '处理人受理待受理工单')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2007, '工单驳回', 2001, 6, '', '', '', '', 1, 0, 'F', '0', '0', 'demo:ticket:reject', '#', 'B0001', sysdate(), '', NULL, '主管或管理员驳回待受理工单')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

INSERT INTO sys_menu (menu_id, menu_name, parent_id, order_num, path, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES (2008, '工单完成', 2001, 7, '', '', '', '', 1, 0, 'F', '0', '0', 'demo:ticket:complete', '#', 'B0001', sysdate(), '', NULL, '受理人本人或管理员完成处理中工单')
ON DUPLICATE KEY UPDATE menu_name = VALUES(menu_name), parent_id = VALUES(parent_id), order_num = VALUES(order_num), path = VALUES(path), component = VALUES(component), query = VALUES(query), route_name = VALUES(route_name), is_frame = VALUES(is_frame), is_cache = VALUES(is_cache), menu_type = VALUES(menu_type), visible = VALUES(visible), status = VALUES(status), perms = VALUES(perms), icon = VALUES(icon), remark = VALUES(remark);

-- ----------------------------------------------------------------------------
-- 6. 角色-菜单授权（按 role_key + 固定 menu_id 关联；重复执行不新增）
--    超级管理员角色（role_key = admin）由框架通配权限放行，不写 sys_role_menu。
--    common 普通用户不授予任何 demo:ticket:* 权限。
-- ----------------------------------------------------------------------------
-- 示例主管：目录、列表菜单、查询、驳回
INSERT INTO sys_role_menu (role_id, menu_id)
SELECT r.role_id, m.menu_id
FROM sys_role r
JOIN sys_menu m ON m.menu_id IN (2000, 2001, 2002, 2007)
WHERE r.role_key = 'demo_manager' AND r.del_flag = '0'
  AND NOT EXISTS (SELECT 1 FROM sys_role_menu rm WHERE rm.role_id = r.role_id AND rm.menu_id = m.menu_id);

-- 示例处理人：目录、列表菜单、查询、受理、完成
INSERT INTO sys_role_menu (role_id, menu_id)
SELECT r.role_id, m.menu_id
FROM sys_role r
JOIN sys_menu m ON m.menu_id IN (2000, 2001, 2002, 2006, 2008)
WHERE r.role_key = 'demo_handler' AND r.del_flag = '0'
  AND NOT EXISTS (SELECT 1 FROM sys_role_menu rm WHERE rm.role_id = r.role_id AND rm.menu_id = m.menu_id);

-- 示例申请人：目录、列表菜单、查询、新建、编辑、取消
INSERT INTO sys_role_menu (role_id, menu_id)
SELECT r.role_id, m.menu_id
FROM sys_role r
JOIN sys_menu m ON m.menu_id IN (2000, 2001, 2002, 2003, 2004, 2005)
WHERE r.role_key = 'demo_requester' AND r.del_flag = '0'
  AND NOT EXISTS (SELECT 1 FROM sys_role_menu rm WHERE rm.role_id = r.role_id AND rm.menu_id = m.menu_id);

-- ----------------------------------------------------------------------------
-- 7. 示例角色内置人员（幂等：按工号定位；不写入演示工单，不创建部门）
--    B0002 示例申请人 → demo_requester
--    B0003 示例处理人 → demo_handler
--    B0004 示例主管   → demo_manager
--    初始口令散列沿用基线内置管理员的公开占位值；首次登录后请立即修改。
-- ----------------------------------------------------------------------------
INSERT INTO sys_user (employee_id, dept_id, nick_name, user_type, email, phonenumber, sex, avatar, password, status, del_flag, login_ip, login_date, pwd_update_date, create_by, create_time, update_by, update_time, remark)
SELECT 'B0002', 100, '示例申请人', '00', 'requester@mousse.local', '', '2', '', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '0', '0', '', NULL, NULL, 'B0001', sysdate(), '', NULL, '内置示例申请人：提交并管理仅属于自己的工单'
WHERE NOT EXISTS (SELECT 1 FROM sys_user u WHERE u.employee_id = 'B0002');

INSERT INTO sys_user (employee_id, dept_id, nick_name, user_type, email, phonenumber, sex, avatar, password, status, del_flag, login_ip, login_date, pwd_update_date, create_by, create_time, update_by, update_time, remark)
SELECT 'B0003', 100, '示例处理人', '00', 'handler@mousse.local', '', '2', '', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '0', '0', '', NULL, NULL, 'B0001', sysdate(), '', NULL, '内置示例处理人：受理待受理池工单并完成本人处理中的工单'
WHERE NOT EXISTS (SELECT 1 FROM sys_user u WHERE u.employee_id = 'B0003');

INSERT INTO sys_user (employee_id, dept_id, nick_name, user_type, email, phonenumber, sex, avatar, password, status, del_flag, login_ip, login_date, pwd_update_date, create_by, create_time, update_by, update_time, remark)
SELECT 'B0004', 100, '示例主管', '00', 'manager@mousse.local', '', '2', '', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '0', '0', '', NULL, NULL, 'B0001', sysdate(), '', NULL, '内置示例主管：查看全部工单并驳回待受理工单'
WHERE NOT EXISTS (SELECT 1 FROM sys_user u WHERE u.employee_id = 'B0004');

-- 绑定角色：按演示工号与 role_key 关联，重复执行不新增。
INSERT INTO sys_user_role (user_id, role_id)
SELECT u.user_id, r.role_id
FROM sys_user u
JOIN sys_role r ON r.role_key = 'demo_requester' AND r.del_flag = '0'
WHERE u.employee_id = 'B0002' AND u.del_flag = '0'
  AND NOT EXISTS (SELECT 1 FROM sys_user_role ur WHERE ur.user_id = u.user_id AND ur.role_id = r.role_id);

INSERT INTO sys_user_role (user_id, role_id)
SELECT u.user_id, r.role_id
FROM sys_user u
JOIN sys_role r ON r.role_key = 'demo_handler' AND r.del_flag = '0'
WHERE u.employee_id = 'B0003' AND u.del_flag = '0'
  AND NOT EXISTS (SELECT 1 FROM sys_user_role ur WHERE ur.user_id = u.user_id AND ur.role_id = r.role_id);

INSERT INTO sys_user_role (user_id, role_id)
SELECT u.user_id, r.role_id
FROM sys_user u
JOIN sys_role r ON r.role_key = 'demo_manager' AND r.del_flag = '0'
WHERE u.employee_id = 'B0004' AND u.del_flag = '0'
  AND NOT EXISTS (SELECT 1 FROM sys_user_role ur WHERE ur.user_id = u.user_id AND ur.role_id = r.role_id);

-- 内置人员占用 B0001-B0004，后续默认工号从 B0005 开始；重跑不回退已经分配过的序列。
UPDATE sys_employee_sequence
SET next_value = 5, update_time = sysdate()
WHERE seq_name = 'employee_id' AND next_value < 5;
