#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工程 E2E / 静态契约统一入口。

分层与前置：
  static：纯源码扫描，不连后端/MySQL/Redis，秒级，Task 自检与 CI repo-gate 运行；
  local ：需要已启动后端 + MySQL + Redis 与测试账号的本地场景，脚本自行准备/清理，版本冻结/人工触发的 E2E 运行。
用法：
  python e2e/run.py static [--list] [--only name,...] [-v]
  python e2e/run.py local  [--list] [--only name,...] [-v]
退出码：0 全部通过（允许跳过）；1 失败/超时/前置不满足；2 用法错误。
"""
from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATIC_SUITE = [
    ("version_contract.py", [], "版本四源一致与中文 CHANGELOG 口径"),
    ("sql_contract.py", [], "SQL 基线唯一约束与工号序列、示例增量幂等、B0001–B0004 内置人员与角色绑定、菜单与字典集合"),
    ("permission_contract.py", [], "Controller @PreAuthorize、SQL 权限、权限矩阵、前端引用四方对账"),
    ("frontend_contract.py", [], "五皮肤/令牌/加载/品牌资产、用户说明、排序与工号口径、自动工号分配与人员展示接入"),
    ("vue_sfc_check.cjs", [], "用前端本地 Vue 编译器点检 .vue 模板结构与注释配对"),
]
LOCAL_SUITE = [
    ("native_baseline_lifecycle.py", [], "原生后台真实 HTTP 回归：默认工号顺序分配与显式推进、工号/拼音排序、科室子树与角色叠加筛选（需专用测试实例，见 e2e/README.md）"),
    ("demo_ticket_lifecycle.py", [], "示例工单真实 HTTP 回归：三角色范围、受理/驳回/完成/取消、并发 409/403、终态拒绝（需专用测试实例，见 e2e/README.md）"),
]


def list_suite(name: str, suite: list[tuple[str, list[str], str]]) -> None:
    print(f"{name} 场景清单（{len(suite)} 项）：")
    for script, args, desc in suite:
        command = " ".join([command_for(script), *args])
        print(f"  {Path(script).stem:<28} {desc}\n    {command}")


def command_for(script: str) -> str:
    return f"node e2e/{script}" if script.endswith(".cjs") else f"{sys.executable} e2e/{script}"


def precheck() -> list[str]:
    errors: list[str] = []
    base = os.environ.get("E2E_BASE", "http://127.0.0.1:8080")
    host_port = base.split("//", 1)[-1].split("/", 1)[0]
    host, _, port = host_port.partition(":")
    try:
        with socket.create_connection((host, int(port or "80")), timeout=1.5):
            pass
    except OSError:
        errors.append(f"后端不可达：{base}（先启动测试实例或设置 E2E_BASE）")
    return errors


def use_utf8_stdio() -> None:
    """Windows 非 UTF-8 终端/管道下统一 UTF-8，避免中文输出或 ©、替换字符触发编码异常。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except (AttributeError, OSError, ValueError):
            pass


def main(argv: list[str]) -> int:
    use_utf8_stdio()
    parser = argparse.ArgumentParser(description="静态契约 / 本地 E2E 统一入口")
    parser.add_argument("layer", choices=["static", "local"])
    parser.add_argument("--list", action="store_true", help="只列清单不执行")
    parser.add_argument("--only", default="", help="逗号分隔的场景名（不带 .py/.cjs）")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv[1:])
    suite = STATIC_SUITE if args.layer == "static" else LOCAL_SUITE
    if args.list:
        list_suite(args.layer, suite)
        return 0
    selected = [item.strip() for item in args.only.split(",") if item.strip()]
    names = {Path(script).stem for script, _, _ in suite} | {script for script, _, _ in suite}
    unknown = [name for name in selected if name not in names]
    if unknown:
        print(f"未知场景：{unknown}；可用：{sorted(names)}", file=sys.stderr)
        return 2
    todo = [item for item in suite if not selected or Path(item[0]).stem in selected or item[0] in selected]
    if args.layer == "local":
        errors = precheck()
        if errors:
            for e in errors:
                print(f"[前置失败] {e}", file=sys.stderr)
            return 1
    results: list[tuple[str, bool, float, str]] = []
    for script, extra, desc in todo:
        cmd = (["node", str(ROOT / "e2e" / script)] if script.endswith(".cjs") else [sys.executable, "-B", str(ROOT / "e2e" / script)]) + extra
        started = time.monotonic()
        child_env = os.environ.copy()
        child_env["PYTHONIOENCODING"] = "utf-8"
        child_env["PYTHONUTF8"] = "1"
        try:
            proc = subprocess.run(cmd, cwd=ROOT, env=child_env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=args.timeout)
            elapsed = time.monotonic() - started
            output = (proc.stdout + proc.stderr).strip()
            ok = proc.returncode == 0
        except subprocess.TimeoutExpired as exc:
            elapsed = time.monotonic() - started
            output = f"超时（{args.timeout}s）"
            ok = False
        results.append((script, ok, elapsed, output))
        print(f"{'通过' if ok else '失败'}  {script}  ({elapsed:.1f}s)  {desc}")
        if ok and args.verbose and output:
            print(output)
    failed = [r for r in results if not r[1]]
    if failed:
        print("\n失败场景完整输出：", file=sys.stderr)
        for script, _, _, output in failed:
            print(f"--- {script} ---\n{output}\n", file=sys.stderr)
    print(f"\n合计 {len(results)} 项：通过 {len(results) - len(failed)}，失败 {len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
