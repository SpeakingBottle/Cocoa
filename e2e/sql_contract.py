#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""增量 SQL 数据边界、幂等写法与示例权限静态契约（不连接数据库）。"""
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


def main() -> int:
    errors: list[str] = []
    scripts = sorted(p for p in SQL_DIR.glob("*.sql") if p.name not in {"ry_20260417.sql", "quartz.sql"})
    demo_scripts = [p for p in scripts if "demo_ticket" in p.read_text(encoding="utf-8-sig")]
    if not demo_scripts:
        # 初始化收尾后的项目已清理示例模块：此处只核对基线卫生，新业务 SQL 由项目自己的契约守护。
        base = (SQL_DIR / "ry_20260417.sql").read_text(encoding="utf-8-sig")
        if "系统工具" in base or "gen_table" in base:
            errors.append("基线 SQL 仍含已下线的系统工具或代码生成表")
        for key in ("sys.index.skinName", "sys.index.sideTheme"):
            if key in base:
                errors.append(f"基线 SQL 仍含未使用的残留参数 {key}")
        for token in ("若依科技", "ry@qq.com", "ry@163.com", "'mousse', sysdate()"):
            if token in base:
                errors.append(f"基线 SQL 仍含若依内置数据残留：{token}")
        for item in errors:
            print(f"[sql] {item}", file=sys.stderr)
        if not errors:
            print("[sql] 当前项目已清理示例模块，基线 SQL 卫生检查通过")
        return 1 if errors else 0
    if len(demo_scripts) != 1 or len(scripts) != 1:
        errors.append(f"应恰有一份示例增量 SQL，实际：{[p.name for p in scripts]}")
    if not errors:
        base = (SQL_DIR / "ry_20260417.sql").read_text(encoding="utf-8-sig")
        if not re.search(r"insert into sys_user values\(1,\s+100,\s+'admin',\s+'慕斯',", base):
            errors.append("基线内置管理员应为工号 admin、昵称 慕斯")
        if "'mousse', sysdate()" in base or "'mousse', sysdate()" in demo_scripts[0].read_text(encoding="utf-8-sig"):
            errors.append("种子数据的创建者/更新者仍残留旧工号 mousse")

    if not errors:
        scripts = demo_scripts
        sql = scripts[0].read_text(encoding="utf-8-sig")
        code = re.sub(r"/\*.*?\*/|--[^\n]*", "", sql, flags=re.S)  # 去注释后再看真实语句
        if re.search(r"\b(DROP\s+TABLE|TRUNCATE|DELETE\s+FROM)\b", code, re.I):
            errors.append("增量 SQL 不得包含 DROP/TRUNCATE/DELETE 清理语句")
        protected = ("sys_user", "sys_user_role", "sys_dept", "sys_post", "sys_user_post")
        targets = re.findall(r"\b(?:INSERT\s+INTO|REPLACE\s+INTO|UPDATE|DELETE\s+FROM|INSERT\s+IGNORE\s+INTO)\s+`?([a-zA-Z0-9_]+)`?", code, re.I)
        bad = sorted({t.lower() for t in targets if t.lower() in protected})
        if bad:
            errors.append(f"版本增量禁止写入组织/账号表：{bad}")
        if re.search(r"\$2[aby]\$\d\d\$", sql) or re.search(r"\b(?:admin123|123456|password)\b", sql, re.I):
            errors.append("SQL 中不得写入口令散列或弱口令字面量")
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
        if "role_key = 'common'" in sql or 'role_key="common"' in sql:
            errors.append("common 是原生角色，不应由示例授权脚本补写")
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
        print(f"[sql] 检查 {scripts[0].name}：权限 {len(perms)} 个、菜单 ID {len(menu_ids & EXPECTED_MENU_IDS)} 个")
    for item in errors:
        print(f"[sql] {item}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
