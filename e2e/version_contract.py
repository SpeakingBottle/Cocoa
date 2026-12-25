#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""版本元数据与模板版本静态契约（纯标准库）。"""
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
    template_version = ROOT / ".template-version"
    if template_version.exists():
        tv = template_version.read_text(encoding="utf-8").strip()
        manifest_path = ROOT / ".template-manifest.json"
        if tv != version:
            errors.append(f".template-version={tv} 与产品版本 {version} 不一致")
        if not manifest_path.is_file():
            errors.append("模板源缺少 .template-manifest.json")
        else:
            manifest = json.loads(read(".template-manifest.json"))
            if manifest.get("template") != "Mousse" or manifest.get("versionSource") != ".template-version":
                errors.append("模板清单的 template/versionSource 不符合约定")
            defaults = manifest.get("defaults", {})
            for key in ("zhName", "enName", "slug", "author", "year"):
                if key not in defaults:
                    errors.append(f"模板清单缺少 defaults.{key}")
            initializer = ROOT / str(manifest.get("initializer", ""))
            if not initializer.is_file():
                errors.append(f"模板清单指向的初始化器不存在：{initializer}")
            if not (ROOT / ".agents/skills/project-init/SKILL.md").is_file():
                errors.append("模板源缺少 project-init 技能说明")
            changelog = read("CHANGELOG.md")
            if not changelog.startswith("# 变更日志"):
                errors.append("CHANGELOG.md 必须使用中文标题")
            if "慕斯模板自身" not in changelog:
                errors.append("模板源 CHANGELOG.md 缺少模板自身说明")
    elif (ROOT / ".template-manifest.json").exists():
        errors.append("缺少 .template-version 却残留模板清单（部分初始化）")
    if not re.search(r"^## \[(?:未发布|未釋放|Unreleased|" + re.escape(str(version)) + r")\]", read("CHANGELOG.md"), re.M):
        errors.append("CHANGELOG.md 缺少未发布或当前版本中文/标准节")
    for item in errors:
        print(f"[version] {item}", file=sys.stderr)
    if errors:
        return 1
    print(f"[version] 四处版本一致：{version}" + ("；模板源状态已校验" if template_version.exists() else "；已初始化项目"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
