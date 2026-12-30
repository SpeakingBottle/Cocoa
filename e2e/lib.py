# -*- coding: utf-8 -*-
"""e2e 本地场景共用的标准库 HTTP 客户端（无第三方依赖）。"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request


class ApiResponse:
    def __init__(self, status: int, body: dict):
        self.status = status
        self.body = body
        self.code = body.get("code") if isinstance(body, dict) else None
        self.msg = body.get("msg") if isinstance(body, dict) else None
        self.data = body.get("data") if isinstance(body, dict) else None

    def __repr__(self) -> str:
        return f"ApiResponse(http={self.status}, code={self.code}, msg={self.msg!r})"


class Api:
    def __init__(self, base: str, token: str | None = None):
        self.base = base.rstrip("/")
        self.token = token

    def request(self, method: str, path: str, payload: dict | None = None, timeout: float = 20) -> ApiResponse:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        headers = {"Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
                status = resp.status
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            status = exc.code
        except OSError as exc:
            raise RuntimeError(f"请求失败 {method} {path}：{exc}") from exc
        try:
            body = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            body = {"code": None, "msg": raw[:240]}
        return ApiResponse(status, body)

    def get(self, path: str) -> ApiResponse:
        return self.request("GET", path)

    def post(self, path: str, payload: dict) -> ApiResponse:
        return self.request("POST", path, payload)

    def put(self, path: str, payload: dict) -> ApiResponse:
        return self.request("PUT", path, payload)

    def delete(self, path: str) -> ApiResponse:
        return self.request("DELETE", path)


def env(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise SystemExit(f"缺少环境变量 {name}；本地 E2E 只连接专用测试实例，配置见 e2e/README.md")
    return value


def login(base: str, prefix: str) -> Api:
    if os.environ.get("E2E_CAPTCHA_DISABLED") != "1":
        raise SystemExit("本地 E2E 需要专用测试实例关闭验证码，并显式设置 E2E_CAPTCHA_DISABLED=1；不要对生产或共享环境运行。")
    username = env(f"E2E_{prefix}_USERNAME")
    password = env(f"E2E_{prefix}_PASSWORD")
    api = Api(base)
    resp = api.post("/login", {"username": username, "password": password, "code": "", "uuid": ""})
    token = resp.body.get("token") or (resp.data.get("token") if isinstance(resp.data, dict) else None)
    if resp.status != 200 or resp.code != 200 or not token:
        raise AssertionError(f"{prefix} 登录失败：{resp.body}")
    return Api(base, token)


def q(value: object) -> str:
    return urllib.parse.quote(str(value), safe="")


def ok(resp: ApiResponse, where: str, expected: int = 200) -> ApiResponse:
    if resp.status != 200 or resp.code != expected:
        raise AssertionError(f"{where}：期望业务码 {expected}，实际 {resp!r}, data={str(resp.data)[:300]}")
    return resp


def deny(resp: ApiResponse, where: str, expected_set: set[int]) -> None:
    if resp.code not in expected_set:
        raise AssertionError(f"{where}：期望业务码之一 {sorted(expected_set)}，实际 {resp!r}, data={str(resp.data)[:300]}")
