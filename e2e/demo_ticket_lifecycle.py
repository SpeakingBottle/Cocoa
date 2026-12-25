#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""示例工单真实 HTTP 生命周期回归（本地专用测试实例）。

需要四个测试账号：申请人、处理人、主管、管理员，且测试服务使用可丢弃的专用库并临时关闭验证码。
脚本通过公开 HTTP 接口创建带 `E2E自动化-` 前缀的工单，验证权限、归属、状态机、并发受理与日志；不做数据库清理。
不连接生产/共享环境；不读取也不保存口令散列。配置见 e2e/README.md。
"""
from __future__ import annotations

import os
import sys
import threading
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")
from lib import Api, ApiResponse, deny, env, login, ok, q

BASE = os.environ.get("E2E_BASE", "http://127.0.0.1:8080")
STAMP = date.today().strftime("%m%d%H%M%S") + f"{os.getpid() % 1000:03d}"


def payload(title: str, ticket_type: str = "fault", priority: str = "medium") -> dict:
    return {
        "title": title,
        "ticketType": ticket_type,
        "priority": priority,
        "expectedDate": (date.today() + timedelta(days=7)).isoformat(),
        "description": "E2E 自动化创建\n第二行用于验证正文完整读取。",
    }


def create(api: Api, title: str, **kwargs) -> str:
    resp = ok(api.post("/demo/ticket", payload(title, **kwargs)), f"创建 {title}")
    data = resp.data if isinstance(resp.data, dict) else {}
    ticket_id = data.get("ticketId")
    if not isinstance(ticket_id, str) or not ticket_id.isdigit():
        raise AssertionError(f"创建响应 ticketId 应为数字字符串（Jackson 3 Long 序列化契约）：{resp.body}")
    return ticket_id


def detail(api: Api, ticket_id: str) -> dict:
    data = ok(api.get(f"/demo/ticket/{q(ticket_id)}"), f"读取 {ticket_id} 详情").data
    if not isinstance(data, dict) or not isinstance(data.get("ticket"), dict):
        raise AssertionError(f"详情响应应包含 ticket 与 logs：{data!r}")
    ticket = dict(data["ticket"])
    ticket["logs"] = data.get("logs") or []
    return ticket


def visible_ids(api: Api) -> set[str]:
    resp = ok(api.get("/demo/ticket/list?pageNum=1&pageSize=100"), "查询列表")
    # RuoYi TableDataInfo 的 rows/total 在响应顶层（与 code/msg 同级）；兼容封装到 data 的实现。
    container = resp.body if isinstance(resp.body.get("rows"), list) else resp.data
    rows = container.get("rows") if isinstance(container, dict) else None
    if not isinstance(rows, list):
        raise AssertionError(f"列表响应缺少 rows：{str(resp.body)[:240]}")
    # 列表 VO 可保留 description 字段占位（通常为 null），但不得下发任何正文内容；完整正文只在详情接口返回。
    if any(row.get("description") not in (None, "") for row in rows):
        raise AssertionError("列表行不应下发 description 正文；完整内容只在详情返回")
    return {str(row["ticketId"]) for row in rows}


def last_log(api: Api, ticket_id: str, action: str) -> dict:
    logs = detail(api, ticket_id).get("logs") or []
    for log in reversed(logs):
        if log.get("action") == action:
            return log
    raise AssertionError(f"详情缺少动作日志 {action}：{logs}")


def main() -> int:
    requester = login(BASE, "REQUESTER")
    handler = login(BASE, "HANDLER")
    manager = login(BASE, "MANAGER")
    admin = login(BASE, "ADMIN")
    checks = 0

    def expect(condition: bool, message: str) -> None:
        nonlocal checks
        if not condition:
            raise AssertionError(message)
        checks += 1

    # 1. 申请人提交 → 处理人受理并完成；编号服务端生成、状态字符串、时间线有序。
    t1_title = f"E2E自动化-{STAMP}-主链"
    t1 = create(requester, t1_title)
    d1 = detail(requester, t1)
    expect(d1["status"] == "pending" and d1["title"] == t1_title, "新工单应为 pending 且标题一致")
    expect(d1["description"].endswith("第二行用于验证正文完整读取。"), "详情应保留正文换行")
    expect(t1 in visible_ids(requester), "申请人应看到自己创建的工单")
    expect(t1 in visible_ids(manager) and t1 in visible_ids(handler), "主管/处理人应看到待受理池工单")
    deny(admin.put(f"/demo/ticket/{q(t1)}", {k: v for k, v in payload("管理员越权修改").items() if k != "ticketType"}), "管理员编辑非本人申请", {403})
    ok(manager.post(f"/demo/ticket/{q(t1)}/accept", {}), "主管无受理权限", 403)
    ok(handler.post(f"/demo/ticket/{q(t1)}/accept", {}), "处理人受理")
    expect(detail(handler, t1)["status"] == "processing", "受理后应为 processing")
    ok(requester.put(f"/demo/ticket/{q(t1)}", {k: v for k, v in payload("x").items() if k != "ticketType"}), "处理中不允许申请人编辑", 409)
    ok(handler.post(f"/demo/ticket/{q(t1)}/complete", {"remark": "  E2E 完成说明  "}), "处理人完成")
    final1 = detail(requester, t1)
    expect(final1["status"] == "completed", "完成后应为 completed")
    actions = [log["action"] for log in final1["logs"]]
    expect(actions == ["submit", "accept", "complete"], f"时间线应有序 submit→accept→complete，实际 {actions}")
    expect(final1["logs"][-1].get("remark") == "E2E 完成说明", "完成备注应 trim 后落库")
    expect(all(isinstance(log.get("logId"), str) and log["logId"].isdigit() for log in final1["logs"]), "日志 ID 应为数字字符串")
    deny(handler.post(f"/demo/ticket/{q(t1)}/complete", {"remark": "重复完成"}), "终态重复完成", {409})
    deny(requester.put(f"/demo/ticket/{q(t1)}", {k: v for k, v in payload("终态编辑").items() if k != "ticketType"}), "终态编辑", {409})

    # 2. 编辑只限本人待受理；改类型被忽略；编辑不写日志；管理员非本人不可编辑。
    t2 = create(requester, f"E2E自动化-{STAMP}-编辑")
    edited = payload("E2E自动化-编辑后", ticket_type="other", priority="high")
    ok(requester.put(f"/demo/ticket/{q(t2)}", {k: v for k, v in edited.items() if k != "ticketType"}), "申请人编辑本人待受理")
    d2 = detail(requester, t2)
    expect(d2["title"].endswith("编辑后") and d2["priority"] == "high" and d2["ticketType"] == "fault", "编辑应更新可写字段并保持类型不可改")
    expect([log["action"] for log in d2["logs"]] == ["submit"], "编辑不应追加状态日志")
    deny(manager.put(f"/demo/ticket/{q(t2)}", {k: v for k, v in payload("主管编辑").items() if k != "ticketType"}), "主管非申请人编辑", {403})
    ok(manager.post(f"/demo/ticket/{q(t2)}/reject", {"remark": "   "}), "驳回空白原因", 400)
    ok(manager.post(f"/demo/ticket/{q(t2)}/reject", {"remark": " 信息不足，请补充  "}), "主管驳回")
    d2r = detail(requester, t2)
    expect(d2r["status"] == "rejected" and d2r["logs"][-1]["action"] == "reject" and d2r["logs"][-1]["remark"] == "信息不足，请补充", "驳回应进入终态并记录 trim 备注")
    deny(requester.post(f"/demo/ticket/{q(t2)}/reject", {"remark": "越权驳回"}), "申请人无驳回权限", {403})

    # 3. 取消与负向输入。
    t3 = create(requester, f"E2E自动化-{STAMP}-取消")
    ok(handler.post(f"/demo/ticket/{q(t3)}/accept", {}), "取消前置受理")
    deny(requester.post(f"/demo/ticket/{q(t3)}/complete", {"remark": "越权完成"}), "申请人不能完成", {403})
    deny(admin.post(f"/demo/ticket/{q(t3)}/cancel", {"remark": "管理员取消处理中"}), "处理中不可取消", {409})
    t3b = create(requester, f"E2E自动化-{STAMP}-本人取消")
    ok(requester.post(f"/demo/ticket/{q(t3b)}/cancel", {"remark": "  自行撤销  "}), "申请人取消本人待受理")
    d3 = detail(requester, t3b)
    expect(d3["status"] == "cancelled" and d3["logs"][-1]["remark"] == "自行撤销", "取消应记录原因")
    deny(requester.post(f"/demo/ticket/{q(t3b)}/cancel", {"remark": "重复取消"}), "终态重复取消", {409})
    for bad_name, bad in (
        ("空标题", {**payload("x"), "title": "   "}),
        ("超长标题", {**payload("x"), "title": "标" * 121}),
        ("非法类型", payload("x", ticket_type="unknown_type")),
        ("过去日期", {**payload("x"), "expectedDate": (date.today() - timedelta(days=1)).isoformat()}),
    ):
        ok(requester.post("/demo/ticket", bad), f"非法提交-{bad_name}", 400)

    # 4. 并发受理：处理人和管理员同时受理同一待受理单，只允许一个成功；败者不得完成。
    t4 = create(requester, f"E2E自动化-{STAMP}-并发")
    start = threading.Barrier(2)
    results: dict[str, ApiResponse] = {}

    def race(name: str, api: Api) -> None:
        start.wait(timeout=5)
        results[name] = api.post(f"/demo/ticket/{q(t4)}/accept", {})

    threads = [threading.Thread(target=race, args=("handler", handler)), threading.Thread(target=race, args=("admin", admin))]
    for th in threads:
        th.start()
    for th in threads:
        th.join(timeout=30)
    winners = [name for name, resp in results.items() if resp.status == 200 and resp.code == 200]
    expect(len(winners) == 1, f"并发受理应恰有一人成功：{results}")
    loser = "admin" if winners[0] == "handler" else "handler"
    expect(results[loser].code in {403, 409}, f"并发败者应返回 403/409：{results[loser]}")
    winner_api = {"handler": handler, "admin": admin}[winners[0]]
    expect(detail(winner_api, t4)["status"] == "processing", "并发成功后应为 processing")
    ok(winner_api.post(f"/demo/ticket/{q(t4)}/complete", {"remark": "并发胜者完成"}), "并发胜者完成")
    expect(detail(winner_api, t4)["status"] == "completed", "并发胜者完成后状态正确")
    expect(sum(1 for log in detail(winner_api, t4)["logs"] if log["action"] == "accept") == 1, "时间线只应有一条 accept 日志")

    # 5. 管理员自建可编辑、可代办取消/受理/完成；跨范围详情 403；缺失 404；非法 ID 400。
    t5 = create(admin, f"E2E自动化-{STAMP}-管理员自建")
    deny(requester.get(f"/demo/ticket/{q(t5)}"), "申请人读取管理员自建", {403})
    ok(admin.put(f"/demo/ticket/{q(t5)}", {k: v for k, v in payload("E2E自动化-管理员自建已编辑").items() if k != "ticketType"}), "管理员编辑本人申请")
    ok(handler.post(f"/demo/ticket/{q(t5)}/accept", {}), "处理人受理管理员工单")
    ok(admin.post(f"/demo/ticket/{q(t5)}/complete", {"remark": "管理员代办完成"}), "管理员代办完成")
    d5 = detail(admin, t5)
    expect(d5["status"] == "completed" and len(d5["logs"]) == 3, "管理员代办完成状态与日志正确")
    ok(requester.get("/demo/ticket/999999999"), "不存在详情", 404)
    ok(requester.get("/demo/ticket/not-a-number"), "非法 ID", 400)

    print(f"示例工单真实 HTTP 回归通过：{checks} 项断言，创建测试工单 6 张（前缀 E2E自动化-{STAMP}，保留在专用测试库）")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"E2E 断言失败：{exc}", file=sys.stderr)
        raise SystemExit(1)
