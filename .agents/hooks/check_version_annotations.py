#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查活文档与代码注释里的「版本演进标注」。

约定：活文档只描述系统当前状态；「vX.Y.Z 新增 / 修改 / 审查」这类
演进记录只留在 doc/history-version/ 与 CHANGELOG.md。

用法：
    python .agents/hooks/check_version_annotations.py .
    echo '{"tool_input":{"file_path":"a.py","new_string":"# vX.Y.Z：x"}}' \
        | python .agents/hooks/check_version_annotations.py --hook

退出码：0 = 通过；1 = 命中；2 = 用法错误。
"""

from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 需要扫描的文件类型
CODE_EXTS = {
    ".java", ".xml", ".vue", ".ts", ".tsx", ".js", ".jsx", ".py",
    ".yml", ".yaml", ".properties", ".sql", ".go", ".rs", ".c", ".cpp",
    ".h", ".hpp", ".cs", ".kt", ".swift", ".sh", ".ps1", ".rb", ".php",
    ".html", ".css", ".scss",
}
DOC_EXTS = {".md", ".csv", ".drawio", ".txt", ".rst", ".adoc"}
SCAN_EXTS = CODE_EXTS | DOC_EXTS

# 注释起始符；只扫注释段，避免把字符串字面量里的版本号当成演进标注
COMMENT_MARKERS = {
    ".py": ("#",),
    ".sh": ("#",),
    ".ps1": ("#",),
    ".yml": ("#",),
    ".yaml": ("#",),
    ".properties": ("#", "!"),
    ".rb": ("#",),
    ".php": ("//", "#", "/*"),
    ".java": ("//", "/*"),
    ".js": ("//", "/*"),
    ".jsx": ("//", "/*"),
    ".ts": ("//", "/*"),
    ".tsx": ("//", "/*"),
    ".vue": ("//", "/*", "<!--"),
    ".go": ("//", "/*"),
    ".rs": ("//", "/*"),
    ".c": ("//", "/*"),
    ".cpp": ("//", "/*"),
    ".h": ("//", "/*"),
    ".hpp": ("//", "/*"),
    ".cs": ("//", "/*"),
    ".kt": ("//", "/*"),
    ".swift": ("//", "/*"),
    ".sql": ("--", "/*"),
    ".html": ("<!--",),
    ".xml": ("<!--",),
    ".css": ("/*",),
    ".scss": ("/*", "//"),
}

# 整目录或整文件豁免：历史归档、变更日志、技能说明与钩子自身
EXEMPT_PREFIXES = (
    "doc/history-version/",
    "CHANGELOG.md",
    ".agents/skills/",
    ".agents/hooks/",
    ".git/",
    ".claude/",
    "node_modules/",
    "dist/",
    "build/",
    "target/",
    ".venv/",
    "venv/",
    "__pycache__/",
)

SKIP_DIRS = {
    ".git", ".claude", "node_modules", "dist", "build", "target",
    ".venv", "venv", "__pycache__", ".idea", ".vscode",
}

VERSION = r"[vV]\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?"
PATTERNS = (
    # vX.Y.Z：说明
    re.compile(rf"{VERSION}\s*[：:]"),
    # （vX.Y.Z）
    re.compile(rf"[（(]\s*{VERSION}\s*[）)]"),
    # vX.Y.Z 新增 / 修复 / 审查 ...
    re.compile(
        rf"{VERSION}\s*(审查|新增|修改|修复|调整|下线|上线|引入|废弃|迁移|重构|补充|移除)"
    ),
)


def is_exempt(rel_path: str) -> bool:
    """判断相对路径是否在豁免范围内。"""
    rel = rel_path.replace("\\", "/")
    if rel.startswith("./"):
        rel = rel[2:]
    for prefix in EXEMPT_PREFIXES:
        if prefix.endswith("/"):
            if rel.startswith(prefix):
                return True
        elif rel == prefix:
            return True
    return False


def comment_part(path: str, line: str) -> str:
    """取一行中的注释段；整行文档直接返回。"""
    ext = os.path.splitext(path)[1].lower()
    if ext in DOC_EXTS:
        return line
    markers = COMMENT_MARKERS.get(ext)
    if not markers:
        return ""
    positions = [line.find(marker) for marker in markers if marker in line]
    if not positions:
        return ""
    return line[min(positions):]


def scan_text(path: str, text: str, rel_path: str):
    """返回 [(相对路径, 行号, 原文), ...]。"""
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        segment = comment_part(path, line)
        if not segment:
            continue
        if any(pattern.search(segment) for pattern in PATTERNS):
            hits.append((rel_path, lineno, line.strip()))
    return hits


def iter_files(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for filename in filenames:
            ext = os.path.splitext(filename)[1].lower()
            if ext in SCAN_EXTS:
                yield os.path.join(dirpath, filename)


def hook_mode() -> int:
    raw = sys.stdin.read()
    if not raw.strip():
        return 0
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    tool_input = data.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("path") or ""
    text = tool_input.get("new_string") or tool_input.get("content") or ""
    if not path or not text:
        return 0

    try:
        rel = os.path.relpath(os.path.abspath(path), ROOT)
    except ValueError:
        rel = path
    if is_exempt(rel):
        return 0

    hits = scan_text(path, text, rel)
    for rel_path, lineno, line in hits:
        print(f"{rel_path}:{lineno}: {line}")
    if hits:
        print(
            f"\n发现 {len(hits)} 处版本演进标注。请改为描述当前状态；"
            "演进记录放 doc/history-version/ 与 CHANGELOG.md。",
            file=sys.stderr,
        )
        return 1
    return 0


def main(argv) -> int:
    if "--hook" in argv:
        return hook_mode()

    root = "."
    for arg in argv[1:]:
        if not arg.startswith("-"):
            root = arg
            break
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        print(f"目录不存在：{root}", file=sys.stderr)
        return 2

    hits = []
    for path in iter_files(root):
        rel = os.path.relpath(path, root)
        if is_exempt(rel):
            continue
        try:
            with open(path, "r", encoding="utf-8-sig", errors="replace") as handle:
                text = handle.read()
        except OSError:
            continue
        hits.extend(scan_text(path, text, rel))

    for rel_path, lineno, line in hits:
        print(f"{rel_path}:{lineno}: {line}")

    if hits:
        print(
            f"\n发现 {len(hits)} 处版本演进标注。活文档只写当前口径；"
            "演进记录放 doc/history-version/ 与 CHANGELOG.md。",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
