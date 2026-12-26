#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""慕斯（Mousse）后台领域模板 —— 新项目初始化器（品牌阶段）。

本脚本负责第一步：机械、可复核地替换品牌、版权、年份与路径，把产品版本号改为访谈确认的项目起始版本，
重置 CHANGELOG，并写入一次性收尾状态。项目起始版本必须显式传入，不再沿用模板自身版本。
起始版本接受常见写法：1.0、1.0.0、v1.0.0、V1.0.0（可带 -beta.1 形式的预发布后缀）；
前导 v/V 与缺省的小版本/修订号会被规范化，最终统一保存为 1.0.0、1.0.0-beta.1 这样的三段式版本。
访谈后的项目说明、界面文案、文档收尾与模板入口清理由同目录 finalize_project.py 完成。

替换口径（文本文件）：
  慕斯 -> 项目中文名；MOUSSE -> 英文大写；Mousse -> 英文帕斯卡名；mousse -> 小写 slug；
  2026 SpeakingBottle / © 2026 SpeakingBottle -> 新版权年份与版权人；其余 SpeakingBottle -> 新版权人。
文件名与目录名中的 Mousse / mousse 同步改名。随仓库保留的 .agents 技能、钩子也同步品牌，
但 project-init 自身的脚本/说明与待删除的模板自测除外；CHANGELOG.md 不改写而重置为新项目日志。

用法：
  python .agents/skills/project-init/scripts/init_project.py --root . \
    --zh-name 杏子 --en-name Apricot --slug apricot --author "Example Maintainer" --year 2026 \
    --version 0.1.0 --apply

不加 --apply 只做预检和变更摘要。成功写入后状态保存到
.agents/skills/project-init/.init-state.json，供 finalize_project.py 收尾；收尾完成时一并删除。
退出码：0 成功；1 前置/参数错误；2 用法错误。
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

SKIP_DIRS = {".git", "node_modules", "target", "dist", ".idea", ".vscode", "__pycache__"}
# 初始化工具自身与将被删除的模板专用自测保留原样；其余 .agents 技能/钩子说明随新品牌更新。
BRAND_EXEMPT_PREFIXES = (".agents/skills/project-init/",)
BRAND_EXEMPT_FILES = {".agents/hooks/check_template.py"}
# 已归档的模板自身版本报告是历史证据：第一阶段不改写其品牌文本，第二阶段整体清理，不继承给新项目。
ARCHIVE_PREFIX = "doc/history-version/"
STATE_FILE = ".agents/skills/project-init/.init-state.json"
TEXT_EXTS = {
    ".md", ".csv", ".txt", ".py", ".java", ".xml", ".yml", ".yaml", ".properties", ".sql", ".json",
    ".ts", ".tsx", ".js", ".jsx", ".cjs", ".vue", ".scss", ".css", ".html", ".svg", ".sh", ".ps1",
    ".example", ".conf", ".cnf", ".dockerignore", ".editorconfig", ".gitattributes", ".gitignore", ".gitkeep",
}
TEXT_NAMES = {"Dockerfile", "LICENSE", ".env.example", ".env.development", ".env.production", ".env.staging", ".dockerignore", ".gitignore", ".editorconfig", ".gitattributes"}


def fail(message: str, code: int = 1) -> int:
    print(f"初始化失败：{message}", file=sys.stderr)
    return code


PROJECT_VERSION_RE = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?")
_VERSION_INPUT_RE = re.compile(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?(-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?")


def normalize_project_version(raw: str) -> str | None:
    """把用户常见的版本写法规范为三段式；无法理解为版本号时返回 None。

    接受可选的 v/V 前缀、省略修订号或小版本号的写法以及 -beta.1 形式的预发布后缀；
    数值段去掉无意义的前导零。这里只做输入宽容化，不把 v1.0.0、1.0 等正常写法当成错误。
    """
    value = raw.strip() if isinstance(raw, str) else ""
    if value[:1] in {"v", "V"}:
        value = value[1:]
    match = _VERSION_INPUT_RE.fullmatch(value)
    if not match:
        return None
    major, minor, patch, suffix = match.groups()
    normalized = f"{int(major)}.{int(minor or 0)}.{int(patch or 0)}{suffix or ''}"
    return normalized if PROJECT_VERSION_RE.fullmatch(normalized) else None


def build_replacements(zh: str, en: str, slug: str, author: str, year: int, project_version: str) -> list[tuple[str, str]]:
    # 长串优先，避免 © 2026 SpeakingBottle 或带版本号的 SQL 文件名被通用品牌词提前拆开。
    # 慕斯源保留历史增量名 mousse_v0.1.0.sql；派生项目的示例增量以访谈确认的起始版本命名，不沿用模板版本。
    pairs = [
        ("mousse_v0.1.0.sql", f"{slug}_v{project_version}.sql"),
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
        if rel in {"CHANGELOG.md", ".template-version", ".template-manifest.json"} or rel in BRAND_EXEMPT_FILES:
            continue
        if rel.startswith(BRAND_EXEMPT_PREFIXES) or rel.startswith(ARCHIVE_PREFIX):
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
        if any(part in SKIP_DIRS for part in rel.parts) or rel.as_posix().startswith(ARCHIVE_PREFIX):
            continue
        new_rel = rel
        for old, new in pairs:
            if old in {"MOUSSE", "Mousse", "mousse"} or old.endswith(".sql"):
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


def update_project_version(root: Path, template_version: str, project_version: str, apply: bool) -> dict[str, int]:
    """把派生项目的产品版本从模板版本改为访谈确认的起始版本，返回各文件命中次数。

    只改可证明属于产品自身的版本字段：Maven 父工程/子模块父版本与 ruoyi.version、npm 包与锁文件根版本、
    前端设置与用户更新说明当前条目、运行配置版本、Compose 镜像标签。第三方依赖版本保持不变。
    apply=False 时只校验全部锚点，不写入；任一锚点不符即抛错，避免留下版本不一致的半初始化仓库。
    """
    tv = re.escape(template_version)
    pv = project_version
    rules: list[tuple[str, str, int]] = [
        ("backend/pom.xml", rf"(<artifactId>ruoyi</artifactId>\s*<version>){tv}(</version>)", 1),
        ("backend/pom.xml", rf"(<ruoyi\.version>){tv}(</ruoyi\.version>)", 1),
        ("frontend/package.json", rf'(?m)^(  "version": "){tv}(",$)', 1),
        ("frontend/package-lock.json", rf'(?m)^(  "version": "){tv}(",$)', 1),
        ("frontend/package-lock.json", rf'(?m)^(  "packages": \{{\n    "": \{{\n      "name": "[^"]+",\n      "version": "){tv}(",$)', 1),
        ("frontend/src/settings.ts", rf"(const version = '){tv}(')", 1),
        ("frontend/src/config/releaseNotes.ts", rf"(version: '){tv}(')", 1),
        ("backend/ruoyi-admin/src/main/resources/application.yml", rf"(?m)^(  version: ){tv}$", 1),
        ("deploy/config/application.yml", rf"(?m)^(  version: ){tv}$", 1),
        ("deploy/docker-compose.yml", rf"(?m)^(# .+? v){tv}( 最小通用部署)", 1),
        ("deploy/docker-compose.yml", rf"(?m)^(    image: [a-z][a-z0-9-]*-backend:){tv}$", 1),
        ("deploy/docker-compose.yml", rf"(?m)^(    image: [a-z][a-z0-9-]*-frontend:){tv}$", 1),
    ]
    counts: dict[str, int] = {}
    for rel, pattern, expected in rules:
        path = root / rel
        if not path.is_file():
            raise FileNotFoundError(f"版本文件缺失：{rel}")
        text = path.read_text(encoding="utf-8")
        updated, hits = re.subn(pattern, lambda m: m.group(1) + pv + (m.group(2) if m.re.groups >= 2 else ""), text)
        if hits != expected:
            raise ValueError(f"{rel}: 版本锚点命中 {hits} 次，期望 {expected} 次（{pattern}）")
        counts[rel] = counts.get(rel, 0) + hits
        if apply:
            path.write_text(updated, encoding="utf-8", newline="")
    for child in sorted((root / "backend").glob("*/pom.xml")):
        rel = child.relative_to(root).as_posix()
        pattern = rf"(<parent>\s*<artifactId>ruoyi</artifactId>\s*<groupId>com\.ruoyi</groupId>\s*<version>){tv}(</version>)"
        text = child.read_text(encoding="utf-8")
        updated, hits = re.subn(pattern, lambda m: m.group(1) + pv + m.group(2), text)
        if hits != 1:
            raise ValueError(f"{rel}: Maven 父工程版本锚点命中 {hits} 次，期望 1 次")
        counts[rel] = hits
        if apply:
            child.write_text(updated, encoding="utf-8", newline="")
    return counts


def reset_changelog(root: Path, template_version: str, project_version: str, apply: bool) -> None:
    content = "\n".join([
        "# 变更日志",
        "",
        "本文件记录本项目自身的工程变更；面向使用者的版本说明在 `frontend/src/config/releaseNotes.ts`。",
        "",
        "## [未发布]",
        "",
        "### 新增",
        "",
        f"- 基于慕斯（Mousse）后台管理模板 `v{template_version}` 初始化项目骨架，起始版本为 `v{project_version}`；替换默认品牌文案、版权信息与项目元数据。",
        "",
    ])
    if apply:
        (root / "CHANGELOG.md").write_text(content, encoding="utf-8", newline="")


def write_state(root: Path, template_version: str, project_version: str, args: argparse.Namespace) -> None:
    """记录仅供 finalize_project.py 读取的最小身份信息；收尾时随技能目录删除。"""
    state = {
        "schema": 2,
        "template": {"name": "Mousse", "version": template_version},
        "project": {
            "zhName": args.zh_name.strip(),
            "enName": args.en_name,
            "slug": args.slug,
            "author": args.author.strip(),
            "year": args.year,
            "version": project_version,
        },
    }
    state_path = root / STATE_FILE
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="")


def use_utf8_stdio() -> None:
    """Windows 控制台可能是 GBK，品牌计数中的 © 等字符不应让初始化在写入前崩溃。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except (AttributeError, OSError, ValueError):
            pass


def main(argv: list[str]) -> int:
    use_utf8_stdio()
    parser = argparse.ArgumentParser(description="将慕斯模板的默认品牌替换为新项目名称（初始化第一阶段）")
    parser.add_argument("--root", default=".")
    parser.add_argument("--zh-name", required=True)
    parser.add_argument("--en-name", required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--year", type=int, default=date.today().year)
    parser.add_argument("--version", required=True, help="新项目的起始产品版本号（如 1.0、1.0.0、v1.0.0）；由访谈确认，不沿用模板版本")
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
    project_version = normalize_project_version(args.version)
    if project_version is None:
        return fail(f"无法识别起始版本号 {args.version!r}：请输入数字版本，如 1.0、1.0.0 或 v1.0.0，可带 -beta.1 形式的预发布后缀。")
    template_version = version_file.read_text(encoding="utf-8").strip()
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    if manifest.get("template") != "Mousse":
        return fail("模板清单不是慕斯模板。")
    pairs = build_replacements(args.zh_name.strip(), args.en_name, args.slug, args.author.strip(), args.year, project_version)
    counts = replace_text(root, pairs, apply=False)
    renames = rename_paths(root, pairs, apply=False)
    try:
        version_counts = update_project_version(root, template_version, project_version, apply=False)
    except (OSError, ValueError) as exc:
        return fail(f"项目起始版本预检失败：{exc}")
    print(f"模板版本：{template_version}；项目起始版本：{project_version}")
    print(f"品牌替换：{', '.join(f'{k}×{v}' for k, v in counts.items() if v)}")
    print(f"路径改名：{len(renames)} 项")
    for old, new in renames:
        print(f"  {old} -> {new}")
    print("版本写入：" + "，".join(f"{rel}×{hits}" for rel, hits in version_counts.items()))
    if not args.apply:
        print("预检完成，未写入。确认后追加 --apply。")
        return 0
    try:
        replace_text(root, pairs, apply=True)
        rename_paths(root, pairs, apply=True)
        update_project_version(root, template_version, project_version, apply=True)
    except (OSError, ValueError) as exc:
        return fail(f"写入阶段失败：{exc}")
    reset_changelog(root, template_version, project_version, apply=True)
    version_file.unlink()
    manifest_file.unlink()
    write_state(root, template_version, project_version, args)
    print("品牌初始化完成：品牌文案、路径与产品起始版本已替换，CHANGELOG 已重置，模板版本文件已移除。")
    print("下一步：补充项目定位后运行 finalize_project.py 完成文案、文档与模板入口的收尾。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
