#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""产品版本元数据与中文 CHANGELOG 静态契约（纯标准库）。

只检查当前项目自身的版本口径与中文 CHANGELOG，不依赖历史或构建环境。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def main() -> int:
    errors: list[str] = []
    sources = {
        "frontend/package.json": lambda s: json.loads(s).get("version"),
        "frontend/src/settings.ts": lambda s: re.search(r"const version = '([^']+)'", s).group(1),
        "frontend/src/config/releaseNotes.ts": lambda s: re.search(r"version: '([^']+)'", s).group(1),
        "backend/pom.xml": lambda s: re.search(r"<ruoyi\.version>([^<]+)</ruoyi\.version>", s).group(1),
    }
    versions: dict[str, str | None] = {}
    for rel, extract in sources.items():
        try:
            value = extract(read(rel))
        except (OSError, ValueError, AttributeError, KeyError):
            value = None
        versions[rel] = value
        if not value or not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", value):
            errors.append(f"{rel}: 无法解析语义化版本（{value!r}）")
    if len(set(versions.values())) != 1:
        errors.append(f"四处版本不一致：{versions}")
    version = next(iter(versions.values()))
    changelog = read("CHANGELOG.md")
    if not changelog.startswith("# 变更日志"):
        errors.append("CHANGELOG.md 必须使用中文标题")
    if not re.search(r"^## \[(?:未发布|未釋放|Unreleased|" + re.escape(str(version)) + r")\]", changelog, re.M):
        errors.append("CHANGELOG.md 缺少未发布或当前版本节")
    # 模板发布标签带 -Mousse / -Cocoa 后缀，tag CI 校验前必须还原为 CHANGELOG 的纯语义化版本节。
    try:
        ci = read(".github/workflows/ci.yml")
    except OSError:
        ci = ""
    if ci:
        tag_step = ci.split("Release tag changelog consistency", 1)[-1]
        if 'version="${GITHUB_REF_NAME#v}"' not in tag_step:
            errors.append("CI 发布标签一致性步骤缺少从 GITHUB_REF_NAME 取版本的逻辑")
        for suffix in ("-Mousse", "-Cocoa"):
            if f'version="${{version%{suffix}}}"' not in tag_step:
                errors.append(f"CI 发布标签一致性步骤未剥离模板后缀 {suffix}，模板 tag CI 会误报缺少 CHANGELOG 版本节")
        if 'grep -qE "^## \\[${version}\\]" CHANGELOG.md' not in tag_step:
            errors.append("CI 发布标签一致性步骤未按 CHANGELOG 版本节核对")

    for item in errors:
        print(f"[version] {item}", file=sys.stderr)
    if errors:
        return 1
    print(f"[version] 四处版本一致：{version}；CHANGELOG 中文口径与模板发布标签校验通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
