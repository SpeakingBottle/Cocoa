#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""慕斯（Mousse）后台领域模板 —— 新项目品牌初始化器。

只做机械、可复核的品牌替换与路径改名，不替代 project-init 的访谈、README 改写和设计文档初始化。

替换口径（仅文本文件）：
  慕斯 -> 项目中文名；MOUSSE -> 英文大写；Mousse -> 英文帕斯卡名；mousse -> 小写 slug；
  2026 SpeakingBottle / © 2026 SpeakingBottle -> 新版权年份与版权人；其余 SpeakingBottle -> 新版权人。
文件名与目录名中的 Mousse / mousse 同步改名。.agents、CHANGELOG.md 不改写；CHANGELOG 重设为新项目日志。

用法：
  python .agents/skills/project-init/scripts/init_project.py --root . \
    --zh-name 杏子 --en-name Apricot --slug apricot --author "Example Maintainer" --year 2026 --apply

不加 --apply 只做预检和变更摘要。退出码：0 成功；1 前置/参数错误；2 用法错误。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "target", "dist", ".idea", ".vscode", "__pycache__", ".agents"}
TEXT_EXTS = {
    ".md", ".csv", ".txt", ".java", ".xml", ".yml", ".yaml", ".properties", ".sql", ".json",
    ".ts", ".tsx", ".js", ".jsx", ".cjs", ".vue", ".scss", ".css", ".html", ".svg", ".sh", ".ps1",
    ".example", ".conf", ".cnf", ".dockerignore", ".editorconfig", ".gitattributes", ".gitignore", ".gitkeep",
}
TEXT_NAMES = {"Dockerfile", "LICENSE", ".env.example", ".env.development", ".env.production", ".env.staging", ".dockerignore", ".gitignore", ".editorconfig", ".gitattributes"}


def fail(message: str, code: int = 1) -> int:
    print(f"初始化失败：{message}", file=sys.stderr)
    return code


def build_replacements(zh: str, en: str, slug: str, author: str, year: int) -> list[tuple[str, str]]:
    # 长串优先，避免 © 2026 SpeakingBottle 被先行拆开。
    pairs = [
        (f"© {year} SpeakingBottle", f"© {year} {author}"),
        ("© 2026 SpeakingBottle", f"© {year} {author}"),
        ("Copyright (c) 2026 SpeakingBottle", f"Copyright (c) {year} {author}"),
        ("2026 SpeakingBottle", f"{year} {author}"),
        ("SpeakingBottle", author),
        ("MOUSSE", re.sub(r"[^A-Za-z0-9]", "", en).upper()),
        ("Mousse", en),
        ("mousse", slug),
        ("慕斯", zh),
    ]
    return pairs


def iter_files(root: Path) -> list[Path]:
    result: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.is_file() and (path.suffix.lower() in TEXT_EXTS or name in TEXT_NAMES or name.startswith("Dockerfile")):
                result.append(path)
    return result


def replace_text(root: Path, pairs: list[tuple[str, str]], apply: bool) -> dict[str, int]:
    counts = {old: 0 for old, _ in pairs}
    for path in iter_files(root):
        rel = path.relative_to(root).as_posix()
        if rel in {"CHANGELOG.md", ".template-version", ".template-manifest.json"}:
            continue
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8")
        except UnicodeDecodeError:
            continue
        updated = text
        for old, new in pairs:
            hits = updated.count(old)
            if hits:
                counts[old] += hits
                updated = updated.replace(old, new)
        if updated != text and apply:
            path.write_text(updated, encoding="utf-8", newline="")
    return counts


def rename_paths(root: Path, pairs: list[tuple[str, str]], apply: bool) -> list[tuple[str, str]]:
    renames: list[tuple[str, str]] = []
    candidates = sorted((p for p in root.rglob("*") if p.is_file()), key=lambda p: len(p.parts), reverse=True)
    for path in candidates:
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        new_rel = rel
        for old, new in pairs:
            if old in {"MOUSSE", "Mousse", "mousse"}:
                new_rel = Path(*[part.replace(old, new) for part in new_rel.parts])
        if new_rel == rel:
            continue
        target = root / new_rel
        renames.append((rel.as_posix(), new_rel.as_posix()))
        if apply:
            if target.exists():
                raise FileExistsError(f"改名目标已存在：{new_rel.as_posix()}")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(target))
    # 清除改空后的目录。
    if apply:
        for dirpath, dirnames, filenames in os.walk(root, topdown=False):
            p = Path(dirpath)
            if p == root or any(part in SKIP_DIRS for part in p.relative_to(root).parts):
                continue
            try:
                if not any(p.iterdir()):
                    p.rmdir()
            except OSError:
                pass
    return renames


def reset_changelog(root: Path, version: str, apply: bool) -> None:
    content = "\n".join([
        "# 变更日志",
        "",
        "本文件记录本项目自身的工程变更；面向使用者的版本说明在 `frontend/src/config/releaseNotes.ts`。",
        "",
        "## [未发布]",
        "",
        "### 新增",
        "",
        f"- 基于慕斯（Mousse）后台管理模板 `v{version}` 初始化项目骨架，并替换默认品牌文案、版权信息与项目元数据。",
        "",
    ])
    if apply:
        (root / "CHANGELOG.md").write_text(content, encoding="utf-8", newline="")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="将慕斯模板的默认品牌替换为新项目名称")
    parser.add_argument("--root", default=".")
    parser.add_argument("--zh-name", required=True)
    parser.add_argument("--en-name", required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--year", type=int, default=date.today().year)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv[1:])
    root = Path(args.root).resolve()
    version_file = root / ".template-version"
    manifest_file = root / ".template-manifest.json"
    if not version_file.is_file() or not manifest_file.is_file():
        return fail("当前目录不是未初始化的慕斯模板（缺少 .template-version 或清单），不会覆盖已有项目。")
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", args.en_name):
        return fail("英文名需为帕斯卡标识符（如 Apricot、BlueBerry），保证可安全用于组件名。")
    if not re.fullmatch(r"[a-z][a-z0-9-]*", args.slug):
        return fail("slug 只能包含小写字母、数字和连字符，且以字母开头。")
    if not args.zh_name.strip() or not args.author.strip() or not 2000 <= args.year <= 2100:
        return fail("中文名、版权人不能为空，年份应为 2000–2100。")
    if args.en_name in {"Mousse", "Mocha"} and args.slug == "mousse":
        return fail("新项目仍使用模板默认名称，无需初始化。")
    version = version_file.read_text(encoding="utf-8").strip()
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    if manifest.get("template") != "Mousse":
        return fail("模板清单不是慕斯模板。")
    pairs = build_replacements(args.zh_name.strip(), args.en_name, args.slug, args.author.strip(), args.year)
    counts = replace_text(root, pairs, apply=False)
    renames = rename_paths(root, pairs, apply=False)
    print(f"品牌替换：{', '.join(f'{k}×{v}' for k, v in counts.items() if v)}")
    print(f"路径改名：{len(renames)} 项")
    for old, new in renames:
        print(f"  {old} -> {new}")
    if not args.apply:
        print("预检完成，未写入。确认后追加 --apply。")
        return 0
    replace_text(root, pairs, apply=True)
    rename_paths(root, pairs, apply=True)
    reset_changelog(root, version, apply=True)
    version_file.unlink()
    manifest_file.unlink()
    print("初始化写入完成：品牌文案与路径已替换，CHANGELOG 已重置，模板版本文件已移除。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
