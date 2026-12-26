#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原生后台定制点的真实 HTTP 回归（本地专用测试实例）。

覆盖默认工号分配、显式工号推进序列、用户管理科室子树/角色叠加筛选与排序白名单。
只通过公开 HTTP 接口操作管理员与新建的 `E2E基线-` 测试组织/人员；需要可丢弃的专用库并临时关闭验证码。
脚本不连接数据库、不删除数据；重新初始化专用库或丢弃它即可。配置见 e2e/README.md。
"""
from __future__ import annotations

import os
import sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")
from lib import Api, env, login, ok, q

BASE = os.environ.get("E2E_BASE", "http://127.0.0.1:8080")
STAMP = date.today().strftime("%m%d%H%M%S") + f"{os.getpid() % 1000:03d}"


def table(api: Api, path: str, where: str) -> tuple[list[dict], int]:
    resp = ok(api.get(path), where)
    body = resp.body if isinstance(resp.body.get("rows"), list) else resp.data
    rows = body.get("rows") if isinstance(body, dict) else None
    total = body.get("total") if isinstance(body, dict) else None
    if not isinstance(rows, list) or not isinstance(total, int):
        raise AssertionError(f"{where}：响应缺少 rows/total：{str(resp.body)[:260]}")
    return rows, total


def users(api: Api, query: str = "") -> tuple[list[dict], int]:
    suffix = f"&{query}" if query else ""
    return table(api, f"/system/user/list?pageNum=1&pageSize=100{suffix}", f"用户列表 {query or '默认'}")


def employee_ids(rows: list[dict]) -> list[str]:
    return [str(row.get("employeeId")) for row in rows]


def main() -> int:
    admin = login(BASE, "ADMIN")
    checks = 0

    def expect(condition: bool, message: str) -> None:
        nonlocal checks
        if not condition:
            raise AssertionError(message)
        checks += 1

    # 1. 新库内置人员、列表返回字段与角色筛选。
    builtin, total = users(admin)
    expect(total == 4 and set(employee_ids(builtin)) == {"B0001", "B0002", "B0003", "B0004"}, f"新库应恰有 B0001–B0004：{employee_ids(builtin)}")
    expect(all("employeeId" in row and "userName" not in row for row in builtin), "用户列表应输出 employeeId 且不再输出 userName")
    for role_key, expected in (("demo_requester", {"B0002"}), ("demo_handler", {"B0003"}), ("demo_manager", {"B0004"}), ("admin", {"B0001"})):
        rows, total = users(admin, f"{q('params[roleKeys]')}={q(role_key)}")
        expect(total == len(expected) and set(employee_ids(rows)) == expected, f"角色筛选 {role_key} 应命中 {sorted(expected)}，实际 {employee_ids(rows)}")

    # 2. 人员列按姓名拼音排序；工号列双向排序；未知排序列被白名单忽略。
    rows, _ = users(admin, "orderByColumn=nickName&isAsc=asc")
    expect([row.get("nickName") for row in rows] == ["李四", "慕斯", "王五", "张三"], f"昵称拼音升序不符：{[row.get('nickName') for row in rows]}")
    rows, _ = users(admin, "orderByColumn=nickName&isAsc=desc")
    expect([row.get("nickName") for row in rows] == ["张三", "王五", "慕斯", "李四"], f"昵称拼音降序不符：{[row.get('nickName') for row in rows]}")
    rows, _ = users(admin, "orderByColumn=employeeId&isAsc=asc")
    expect(employee_ids(rows) == ["B0001", "B0002", "B0003", "B0004"], f"工号升序不符：{employee_ids(rows)}")
    rows, _ = users(admin, "orderByColumn=employeeId&isAsc=desc")
    expect(employee_ids(rows) == ["B0004", "B0003", "B0002", "B0001"], f"工号降序不符：{employee_ids(rows)}")
    rows, total = users(admin, f"orderByColumn={q('employeeId;drop table sys_user')}&isAsc=ascending")
    expect(total == 4 and set(employee_ids(rows)) == {"B0001", "B0002", "B0003", "B0004"}, "非白名单排序列应被忽略且不影响查询")

    # 3. 建两级测试组织，验证科室子树与角色叠加筛选。
    parent_name = f"E2E基线研发中心-{STAMP}"
    child_name = f"E2E基线平台科-{STAMP}"
    ok(admin.post("/system/dept", {"parentId": 100, "deptName": parent_name, "orderNum": 1, "leader": "", "phone": "", "email": "", "status": "0"}), "新增一级测试部门")
    depts = admin.get("/system/dept/list")
    ok(depts, "查询部门列表")
    dept_rows = depts.data if isinstance(depts.data, list) else depts.body.get("data")
    if not isinstance(dept_rows, list):
        raise AssertionError(f"部门列表缺少 data 数组：{str(depts.body)[:240]}")
    parents = [d for d in dept_rows if d.get("deptName") == parent_name]
    expect(len(parents) == 1, f"应能按名称找到唯一新建一级部门：{parents}")
    parent_id = parents[0]["deptId"]
    ok(admin.post("/system/dept", {"parentId": parent_id, "deptName": child_name, "orderNum": 1, "leader": "", "phone": "", "email": "", "status": "0"}), "新增二级测试科室")
    depts = admin.get("/system/dept/list")
    dept_rows = depts.data if isinstance(depts.data, list) else depts.body.get("data")
    children = [d for d in dept_rows if d.get("deptName") == child_name]
    expect(len(children) == 1, f"应能按名称找到唯一新建二级科室：{children}")
    child_id = children[0]["deptId"]

    roles, _ = table(admin, "/system/role/list?pageNum=1&pageSize=100", "查询角色列表")
    requester_role = next((r for r in roles if r.get("roleKey") == "demo_requester"), None)
    if requester_role is None:
        raise AssertionError(f"缺少 demo_requester 角色：{[r.get('roleKey') for r in roles]}")

    def new_user(nick: str, dept_id: object, role_ids: list, employee_id: str | None = None) -> dict:
        payload = {
            "nickName": nick,
            "deptId": dept_id,
            "password": env("E2E_NEW_USER_PASSWORD"),
            "status": "0",
            "sex": "0",
            "roleIds": role_ids,
            "postIds": [],
        }
        if employee_id is not None:
            payload["employeeId"] = employee_id
        return payload

    # 4. 默认工号由服务端顺序分配：B0005、B0006。
    nick_a = f"E2E基线甲-{STAMP}"
    ok(admin.post("/system/user", new_user(nick_a, parent_id, [])), "新增自动工号用户甲")
    rows, _ = users(admin)
    user_a = next((row for row in rows if row.get("nickName") == nick_a), None)
    expect(user_a is not None and user_a.get("employeeId") == "B0005", f"首个自动工号应为 B0005：{user_a}")
    nick_b = f"E2E基线乙-{STAMP}"
    ok(admin.post("/system/user", new_user(nick_b, child_id, [requester_role["roleId"]])), "新增自动工号用户乙并绑定示例申请人角色")
    rows, _ = users(admin)
    user_b = next((row for row in rows if row.get("nickName") == nick_b), None)
    expect(user_b is not None and user_b.get("employeeId") == "B0006", f"第二个自动工号应为 B0006：{user_b}")

    # 5. 空白工号仍按自动分配；显式 Bnnnn 推进序列，后续自动工号接在其后；重复显式工号被拒。
    ok(admin.post("/system/user", new_user(f"E2E基线丙-{STAMP}", parent_id, [], "  B0042  ")), "显式工号 B0042 新增用户丙")
    nick_d = f"E2E基线丁-{STAMP}"
    ok(admin.post("/system/user", new_user(nick_d, parent_id, [], "   ")), "空白工号新增用户丁")
    rows, _ = users(admin)
    by_nick = {row.get("nickName"): row for row in rows}
    expect(by_nick.get(f"E2E基线丙-{STAMP}", {}).get("employeeId") == "B0042", "显式工号应 trim 后保存为 B0042")
    expect(by_nick.get(nick_d, {}).get("employeeId") == "B0043", f"显式 B0042 后自动工号应为 B0043：{by_nick.get(nick_d)}")
    dup = admin.post("/system/user", new_user(f"E2E基线重复-{STAMP}", parent_id, [], "B0042"))
    expect(dup.code != 200 and "工号已存在" in str(dup.msg), f"重复显式工号应被拒绝：{dup!r} {dup.msg}")
    rows, total = users(admin)
    expect(total == 8, f"初始 4 人 + 4 名新建用户后 total 应为 8，实际 {total}")

    # 6. 编辑不可清空既有工号，原值保持不变。
    detail = ok(admin.get(f"/system/user/{user_a['userId']}"), "读取用户甲详情").data
    if not isinstance(detail, dict) or not isinstance(detail.get("employeeId"), str):
        raise AssertionError(f"用户详情应返回 data.employeeId：{detail!r}")
    edit_payload = {
        "userId": detail["userId"],
        "deptId": detail.get("deptId"),
        "employeeId": "   ",
        "nickName": detail.get("nickName"),
        "email": detail.get("email") or "",
        "phonenumber": detail.get("phonenumber") or "",
        "sex": detail.get("sex") or "0",
        "status": detail.get("status") or "0",
        "roleIds": detail.get("roleIds") if isinstance(detail.get("roleIds"), list) else [],
        "postIds": [],
        "remark": detail.get("remark") or "",
    }
    cleared = admin.put("/system/user", edit_payload)
    expect(cleared.code != 200 and "工号不能为空" in str(cleared.msg), f"编辑清空工号应被拒：{cleared!r} {cleared.msg}")
    after = ok(admin.get(f"/system/user/{user_a['userId']}"), "复核用户甲详情").data
    expect(isinstance(after, dict) and after.get("employeeId") == "B0005", f"被拒后工号应仍为 B0005：{after!r}")

    # 7. 科室子树与角色叠加：父部门含两级人员；子科室只命中直属人员；叠加角色后只保留同时满足者。
    rows, total = users(admin, f"deptId={parent_id}")
    expect(total == 4 and set(employee_ids(rows)) == {"B0005", "B0006", "B0042", "B0043"}, f"一级部门筛选应包含下属科室全部四人：{employee_ids(rows)}")
    rows, total = users(admin, f"deptId={child_id}")
    expect(total == 1 and employee_ids(rows) == ["B0006"], f"二级科室筛选应只命中直属用户乙：{employee_ids(rows)}")
    rows, total = users(admin, f"deptId={parent_id}&{q('params[roleKeys]')}=demo_requester")
    expect(total == 1 and employee_ids(rows) == ["B0006"], f"部门子树 + 角色叠加应只命中同时满足的用户乙：{employee_ids(rows)}")
    rows, total = users(admin, f"deptId={child_id}&{q('params[roleKeys]')}=demo_manager")
    expect(total == 0 and rows == [], f"子科室 + 无匹配角色应为空集：{employee_ids(rows)}")

    # 8. 新数据参与排序：工号升降序镜像，重置语义由不携带排序参数的默认列表验证。
    rows, _ = users(admin, "orderByColumn=employeeId&isAsc=asc")
    asc = employee_ids(rows)
    expect(asc == ["B0001", "B0002", "B0003", "B0004", "B0005", "B0006", "B0042", "B0043"], f"新增后工号升序不符：{asc}")
    rows, _ = users(admin, "orderByColumn=employeeId&isAsc=desc")
    expect(employee_ids(rows) == list(reversed(asc)), f"工号降序应为升序镜像：{employee_ids(rows)}")
    rows, total = users(admin)
    expect(total == 8 and employee_ids(rows) != [] , "默认查询应恢复返回全集")

    print(f"原生后台真实 HTTP 回归通过：{checks} 项断言，新建测试部门 2 个、测试用户 4 名（前缀 E2E基线-{STAMP}，保留在专用测试库）")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"E2E 断言失败：{exc}", file=sys.stderr)
        raise SystemExit(1)
