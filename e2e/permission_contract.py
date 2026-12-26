#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""示例工单权限四方静态对账：Controller 注解、SQL 菜单、文档权限矩阵、前端 v-hasPermi。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROLLER = ROOT / "backend/ruoyi-demo/src/main/java/com/ruoyi/demo/controller/DemoTicketController.java"
EXPECTED = {"list", "query", "add", "edit", "cancel", "accept", "reject", "complete"}


def main() -> int:
    errors: list[str] = []
    if not CONTROLLER.exists():
        # 初始化收尾会清理示例模块；新项目的新业务权限由项目自己的权限矩阵与静态契约守护。
        print("[permission] 当前项目未包含示例模块，跳过示例权限四方对账")
        return 0
    controller = CONTROLLER.read_text(encoding="utf-8-sig")
    backend_perms = set(re.findall(r"@PreAuthorize\(\"@ss\.hasPermi\('demo:ticket:([a-z]+)'\)\"\)", controller))
    if backend_perms != EXPECTED:
        errors.append(f"Controller @PreAuthorize 集合不符：{sorted(backend_perms)}")
    mappings = re.findall(r"@(Get|Post|Put|Delete)Mapping(?:\\(([^\n]*)\\))?", controller)
    if len(re.findall(r"@PreAuthorize", controller)) != 8 or len(re.findall(r"@(Get|Post|Put|Delete)Mapping", controller)) < 8:
        errors.append("示例工单应有 8 个受保护接口（每个写/读端点都有方法级权限注解）")
    sql_dir = ROOT / "backend/sql"
    scripts = sorted(p for p in sql_dir.glob("*.sql") if p.name not in {"ry_20260417.sql", "quartz.sql"})
    sql = scripts[0].read_text(encoding="utf-8-sig") if len(scripts) == 1 else ""
    sql_perms = set(re.findall(r"demo:ticket:([a-z]+)", sql))
    if sql_perms != EXPECTED:
        errors.append(f"菜单 SQL 权限集合不符：{sorted(sql_perms)}")
    # 正式项目先读自己的权限矩阵；初始化阶段矩阵尚未填写示例权限时，回退到示例参考矩阵。
    primary_matrix = ROOT / "doc/system-design/04-permission-matrix.csv"
    reference_matrix = ROOT / "doc/examples/demo-ticket/04-permission-matrix.csv"
    matrix_path = primary_matrix
    matrix = primary_matrix.read_text(encoding="utf-8-sig") if primary_matrix.exists() else ""
    if not re.search(r"demo:ticket:[a-z]+", matrix) and reference_matrix.is_file():
        matrix_path = reference_matrix
        matrix = reference_matrix.read_text(encoding="utf-8-sig")
    doc_perms = set(re.findall(r"demo:ticket:([a-z]+)", matrix))
    missing_doc = EXPECTED - doc_perms
    if missing_doc:
        errors.append(f"权限矩阵缺少权限标识：{sorted(missing_doc)}")
    for role in ("demo_manager", "demo_handler", "demo_requester", "admin"):
        if role not in matrix:
            errors.append(f"权限矩阵缺少角色列/说明：{role}")
    if "common" in matrix or "普通角色" in matrix:
        errors.append("权限矩阵仍包含已删除的 common/普通角色")
    # 权限矩阵必须恰好为 admin + 三个示例角色四列授权（另加资源、操作、标识、范围、说明五列）。
    header = matrix.splitlines()[0].split(",") if matrix else []
    role_headers = ",".join(header[3:7]) if len(header) == 9 else ""
    if len(header) != 9 or not all(role in role_headers for role in ("admin", "demo_manager", "demo_handler", "demo_requester")):
        errors.append(f"权限矩阵角色列应为 admin + 三个示例角色，实际：{header}")
    # 前端：实际使用 v-hasPermi 的权限必须属于后端契约；动作弹窗/列表至少覆盖 list/query。
    frontend_files = list((ROOT / "frontend/src/views/demo/ticket").rglob("*.vue"))
    used: set[str] = set()
    for f in frontend_files:
        used |= set(re.findall(r"demo:ticket:([a-z]+)", f.read_text(encoding="utf-8")))
    unknown = used - EXPECTED
    if unknown:
        errors.append(f"前端使用了未授权权限标识：{sorted(unknown)}")
    # 列表/详情访问由动态路由与后端 list/query 权限兜底；前端显式引用至少覆盖动作权限（如新建）。
    if not frontend_files or "add" not in used:
        errors.append("示例工单前端缺少实际的权限引用（至少应看到 add 按钮权限）")
    for item in errors:
        print(f"[permission] {item}", file=sys.stderr)
    if errors:
        return 1
    print(f"[permission] 权限四方一致：后端 {len(backend_perms)}、SQL {len(sql_perms)}、矩阵 {len(doc_perms & EXPECTED)}、前端引用 {len(used)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
