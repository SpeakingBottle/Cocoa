#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SQL 基线卫生、默认工号规则、内置人员与示例增量幂等静态契约（不连接数据库）。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "backend/sql"
EXPECTED_PERMS = {
    "list", "query", "add", "edit", "cancel", "accept", "reject", "complete",
}
EXPECTED_MENU_IDS = set(range(2000, 2009))
BUILTIN_DEMO_USERS = (
    ("B0002", "张三", "demo_requester"),
    ("B0003", "李四", "demo_handler"),
    ("B0004", "王五", "demo_manager"),
)
KNOWN_INITIAL_HASH = "$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2"


def main() -> int:
    errors: list[str] = []
    base = (SQL_DIR / "ry_20260417.sql").read_text(encoding="utf-8-sig")
    scripts = sorted(p for p in SQL_DIR.glob("*.sql") if p.name not in {"ry_20260417.sql", "quartz.sql"})
    demo_scripts = [p for p in scripts if "demo_ticket" in p.read_text(encoding="utf-8-sig")]
    # 基线卫生与内置管理员工号，在仓库与已初始化项目中都成立。
    if "系统工具" in base or "gen_table" in base:
        errors.append("基线 SQL 仍含已下线的系统工具或代码生成表")
    for key in ("sys.index.skinName", "sys.index.sideTheme"):
        if key in base:
            errors.append(f"基线 SQL 仍含未使用的残留参数 {key}")
    for token in ("若依科技", "ry@qq.com", "ry@163.com", "'mousse', sysdate()"):
        if token in base:
            errors.append(f"基线 SQL 仍含旧内置数据残留：{token}")
    if "'common'" in base or "普通角色" in base or re.search(r"insert into sys_role_menu values \('2',", base):
        errors.append("基线不应再内置 common/普通角色或其菜单授权")
    if not re.search(r"insert into sys_config values\(7,\s*'用户管理-初始密码修改策略',\s*'sys\.account\.initPasswordModify',\s*'0',", base):
        errors.append("基线应默认关闭初始密码修改提醒（sys.account.initPasswordModify=0），首次登录不弹改密提示；管理员仍可在参数设置中显式开启")
    if not demo_scripts:
        # 初始化收尾后的项目已清理示例模块与内置示例人员，只保留通用基线；新业务 SQL 由项目自己的契约守护。
        for item in errors:
            print(f"[sql] {item}", file=sys.stderr)
        if not errors:
            print("[sql] 当前项目已清理示例模块，基线 SQL 卫生检查通过")
        return 1 if errors else 0
    if len(demo_scripts) != 1 or len(scripts) != 1:
        errors.append(f"应恰有一份示例增量 SQL，实际：{[p.name for p in scripts]}")
    if not errors:
        if not re.search(r"insert into sys_user values\(1,\s+100,\s+'B0001',\s+'慕斯',", base):
            errors.append("基线内置管理员应为工号 B0001、昵称 慕斯")
        if "unique key uk_employee_id (employee_id)" not in base:
            errors.append("基线 sys_user.employee_id 缺少唯一约束")
        if "insert into sys_employee_sequence values ('employee_id', 2, sysdate())" not in base:
            errors.append("基线默认工号序列应在内置 B0001 后从 2 开始")
        if "'admin', sysdate()" in base:
            errors.append("基线种子创建者/更新者应使用管理员工号 B0001，而非旧值 admin")

    if not errors:
        scripts = demo_scripts
        sql = scripts[0].read_text(encoding="utf-8-sig")
        code = re.sub(r"/\*.*?\*/|--[^\n]*", "", sql, flags=re.S)  # 去注释后再看真实语句
        if re.search(r"\b(DROP\s+TABLE|TRUNCATE|DELETE\s+FROM)\b", code, re.I):
            errors.append("增量 SQL 不得包含 DROP/TRUNCATE/DELETE 清理语句")
        if "'admin', sysdate()" in sql or "'mousse', sysdate()" in sql:
            errors.append("示例增量种子作者应使用当前内置管理员工号 B0001")
        # 示例模块获准幂等插入三个内置示例人员及角色绑定；组织表仍禁止写入，真实口令/未知散列仍禁止。
        forbidden = ("sys_dept", "sys_post", "sys_user_post")
        targets = re.findall(r"\b(?:INSERT\s+INTO|REPLACE\s+INTO|UPDATE|DELETE\s+FROM|INSERT\s+IGNORE\s+INTO)\s+`?([a-zA-Z0-9_]+)`?", code, re.I)
        bad = sorted({t.lower() for t in targets if t.lower() in forbidden})
        if bad:
            errors.append(f"版本增量禁止写入组织表：{bad}")
        hashes = set(re.findall(r"\$2[aby]\$\d\d\$[./A-Za-z0-9]{53}", code))
        if hashes - {KNOWN_INITIAL_HASH}:
            errors.append("示例 SQL 不得写入未知口令散列或真实口令")
        if code.count(KNOWN_INITIAL_HASH) != 3:
            errors.append("示例 SQL 应仅给 B0002-B0004 三名内置示例人员使用基线的公开初始口令占位散列")
        if re.search(r"'(?:admin123|123456|password)'", code, re.I):
            errors.append("SQL 中不得写入口令明文或弱口令字面量")
        if re.search(r"\b(?:UPDATE|DELETE\s+FROM)\s+sys_user\b", code, re.I):
            errors.append("示例增量只允许按工号 NOT EXISTS 幂等插入内置示例人员，不得更新或删除已有用户")
        for employee_id, nickname, role_key in BUILTIN_DEMO_USERS:
            if not re.search(rf"SELECT '{employee_id}',\s*100,\s*'{nickname}',", code):
                errors.append(f"示例增量缺少内置人员 {nickname}（{employee_id}）")
            if f"WHERE u.employee_id = '{employee_id}'" not in code or f"r.role_key = '{role_key}'" not in code:
                errors.append(f"内置人员 {employee_id} 缺少幂等插入或角色 {role_key} 绑定")
        if not re.search(r"next_value = 5", code) or "next_value < 5" not in code:
            errors.append("示例增量应预置 B0002-B0004 后把默认工号序列推进到 5，且重跑不回退")
        for token in ("CREATE TABLE IF NOT EXISTS demo_ticket", "CREATE TABLE IF NOT EXISTS demo_ticket_log", "WHERE NOT EXISTS", "ON DUPLICATE KEY UPDATE"):
            if token not in sql:
                errors.append(f"增量 SQL 缺少期望的幂等/表结构片段：{token}")
        for dict_type in ("demo_ticket_type", "demo_ticket_priority", "demo_ticket_status", "demo_ticket_action"):
            if f"'{dict_type}'" not in sql:
                errors.append(f"缺少字典 {dict_type}")
            pattern = r"\{\s*dict_type\s*=\s*'" + re.escape(dict_type) + r"'\s*\}|t\.dict_type\s*=\s*'" + re.escape(dict_type) + r"'"
            if not re.search(pattern, sql):
                errors.append(f"字典 {dict_type} 缺少按 dict_value 判重语义")
        for role in ("demo_manager", "demo_handler", "demo_requester"):
            if f"'{role}'" not in sql:
                errors.append(f"缺少示例角色 {role}")
        perms = set(re.findall(r"demo:ticket:([a-z]+)", sql))
        if perms != EXPECTED_PERMS:
            errors.append(f"SQL 示例权限集合不符：{sorted(perms)}，期望 {sorted(EXPECTED_PERMS)}")
        menu_ids = {int(x) for x in re.findall(r"VALUES\s*\((\d{4}),\s*'", code)}
        missing = EXPECTED_MENU_IDS - menu_ids
        if missing:
            errors.append(f"菜单固定区间缺少 ID：{sorted(missing)}")
        # 菜单与授权必须通过角色键定位，避免写死角色自增 ID。
        if "sys_role_menu" in code and "role_key" not in code:
            errors.append("角色授权未按 role_key 定位")
        print(f"[sql] 检查 {scripts[0].name}：内置人员 B0001-B0004、权限 {len(perms)} 个、菜单 ID {len(menu_ids & EXPECTED_MENU_IDS)} 个")
    for item in errors:
        print(f"[sql] {item}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
