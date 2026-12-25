#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""慕斯后台管理领域模板自测。

未初始化（`.template-version` 存在）时：
1. 校验模板源状态：版本一致、初始化技能/钩子/测试资产齐全、默认品牌仍属于慕斯；
2. 把仓库复制到临时目录，运行 project-init 的品牌初始化器，模拟新项目「杏子 / Apricot」，
   断言品牌与路径改名、CHANGELOG 重置、旧品牌不残留、钩子检查通过。
已初始化项目（缺少 .template-version 且无模板清单）直接跳过。
退出码：0 通过或跳过；1 自测失败。
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORE = shutil.ignore_patterns(".git", "node_modules", "target", "dist", "__pycache__", ".pytest_cache", ".playwright-mcp")
REQUIRED = [
    ".template-version", ".template-manifest.json", "AGENTS.md", "README.md", "CHANGELOG.md", "LICENSE", "CONTRIBUTING.md",
    ".agents/skills/project-init/SKILL.md", ".agents/skills/project-init/scripts/init_project.py",
    ".agents/skills/system-design/SKILL.md", ".agents/skills/local-dev-runbook/SKILL.md", ".agents/skills/leader-code-review/SKILL.md",
    ".agents/hooks/check_version_annotations.py", ".agents/hooks/check_doc_tables.py", ".agents/hooks/test_check_version_annotations.py",
    ".github/workflows/ci.yml", "e2e/run.py", "backend/sql/mousse_v0.1.0.sql",
    "doc/history-version/implementation-guide", "doc/history-version/test-report",
    "doc/system-develop/project-development.md", "doc/system-develop/testing-strategy.md", "doc/system-develop/tech-debt.md",
    "doc/system-develop/regression-checklist.md", "doc/system-develop/local-rebuild.md",
    "doc/system-develop/deployment.md", "doc/system-develop/go-live-checklist.md",
]


class Checker:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.passed = 0

    def require(self, condition: bool, message: str) -> None:
        if condition:
            self.passed += 1
        else:
            self.failures.append(message)

    def report(self) -> int:
        if self.failures:
            print("模板自测失败：", file=sys.stderr)
            for item in self.failures:
                print(f"  - {item}", file=sys.stderr)
            return 1
        print(f"模板自测通过：{self.passed} 项检查")
        return 0


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig") if path.exists() else ""


def versions(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    patterns = {
        "frontend/package.json": r'"version"\s*:\s*"([^"]+)"',
        "frontend/src/settings.ts": r"const version = '([^']+)'",
        "frontend/src/config/releaseNotes.ts": r"version: '([^']+)'",
        "backend/pom.xml": r"<ruoyi\.version>([^<]+)</ruoyi\.version>",
    }
    for rel, pattern in patterns.items():
        match = re.search(pattern, text(root / rel))
        result[rel] = match.group(1) if match else ""
    return result


def check_source(root: Path, c: Checker) -> str:
    for rel in REQUIRED:
        c.require((root / rel).exists(), f"缺少模板文件或目录：{rel}")
    version = text(root / ".template-version").strip()
    c.require(re.fullmatch(r"\d+\.\d+\.\d+", version) is not None, f".template-version 不是语义化版本：{version!r}")
    manifest = json.loads(text(root / ".template-manifest.json") or "{}")
    c.require(manifest.get("template") == "Mousse", "模板清单 template 不是 Mousse")
    c.require(manifest.get("defaults", {}).get("zhName") == "慕斯", "模板清单缺少默认中文名")
    c.require(manifest.get("defaults", {}).get("enName") == "Mousse", "模板清单缺少默认英文名")
    found = versions(root)
    c.require(set(found.values()) == {version}, f"模板版本与产品元数据不一致：{found} / {version!r}")
    c.require("SpeakingBottle" in text(root / "LICENSE"), "模板 LICENSE 版权人不是模板作者")
    changelog = text(root / "CHANGELOG.md")
    c.require(changelog.startswith("# 变更日志"), "CHANGELOG.md 不是中文变更日志")
    c.require("慕斯模板自身" in changelog, "CHANGELOG.md 缺少模板自身说明")
    readme = text(root / "README.md")
    c.require("后台管理" in readme and ("领域模板" in readme or "项目模板" in readme), "README 未说明后台领域模板定位")
    c.require("project-init" in readme, "README 未说明从模板派生新项目的初始化方式")
    c.require("NOTICE" not in readme, "README 仍引用已移除的 NOTICE")
    gitignore = text(root / ".gitignore")
    c.require(not re.search(r"(?m)^\s*\.agents/?\s*$", gitignore), ".gitignore 忽略了整个 .agents 目录")
    c.require((root / ".agents/skills/project-init/SKILL.md").exists(), "project-init 技能缺失")
    return version


def scan_old_brand(root: Path, tokens: list[str]) -> list[str]:
    hits: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel.startswith(".agents/") or rel == "CHANGELOG.md" or any(part in {".git", "node_modules", "target", "dist"} for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() not in {".md", ".csv", ".txt", ".java", ".xml", ".yml", ".yaml", ".properties", ".sql", ".json", ".ts", ".tsx", ".js", ".cjs", ".vue", ".scss", ".css", ".html", ".svg", ".sh", ".ps1", ".conf", ".cnf", ".example", ".gitignore", ".editorconfig"} and path.name not in {"Dockerfile", ".gitignore", ".gitattributes", ".dockerignore"}:
            continue
        content = text(path)
        for token in tokens:
            if token in content:
                hits.append(f"{rel}: 仍含模板默认品牌 {token!r}")
                break
    return hits


def simulate(root: Path, version: str, c: Checker) -> None:
    with tempfile.TemporaryDirectory(prefix="mousse-template-") as tmp:
        work = Path(tmp) / "project"
        shutil.copytree(root, work, ignore=IGNORE)
        script = work / ".agents/skills/project-init/scripts/init_project.py"
        cmd = [sys.executable, "-B", str(script), "--root", str(work), "--zh-name", "杏子", "--en-name", "Apricot", "--slug", "apricot", "--author", "Example Maintainer", "--year", "2030", "--apply"]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        c.require(proc.returncode == 0, f"参考初始化执行失败：{proc.stderr.strip() or proc.stdout.strip()}")
        if proc.returncode != 0:
            return
        c.require(not (work / ".template-version").exists(), "初始化后仍保留 .template-version")
        c.require(not (work / ".template-manifest.json").exists(), "初始化后仍保留模板清单")
        c.require((work / "backend/sql/apricot_v0.1.0.sql").exists(), "SQL 增量文件名未随品牌改名")
        c.require(not (work / "backend/sql/mousse_v0.1.0.sql").exists(), "旧 SQL 文件名仍存在")
        c.require((work / "frontend/src/directive/apricotLoading.ts").exists(), "加载指令未随品牌改名")
        c.require((work / "frontend/src/components/ApricotEmpty/index.vue").exists(), "空态组件目录未随品牌改名")
        c.require((work / "frontend/src/assets/images/login-apricot.svg").exists(), "登录背景未随品牌改名")
        pkg = json.loads(text(work / "frontend/package.json"))
        c.require(pkg.get("name") == "apricot-ui", f"package.json name 未重命名：{pkg.get('name')}")
        c.require("杏子 v" in text(work / "frontend/src/settings.ts") and "2030 Example Maintainer" in text(work / "frontend/src/settings.ts"), "settings.ts 默认页脚未替换")
        c.require("APRICOT_LOADING_SVG" in text(work / "frontend/src/config/loading.ts"), "加载器常量未替换")
        c.require("Copyright (c) 2030 Example Maintainer" in text(work / "LICENSE"), "LICENSE 版权人/年份未替换")
        changelog = text(work / "CHANGELOG.md")
        c.require("## [未发布]" in changelog and f"`v{version}`" in changelog, "新项目 CHANGELOG 未按中文初始条目重置")
        c.require("慕斯（Mousse）" in changelog, "新项目 CHANGELOG 缺少模板溯源")
        for hit in scan_old_brand(work, ["慕斯", "Mousse", "MOUSSE", "mousse", "SpeakingBottle"]):
            c.require(False, hit)
        for hook in ("check_version_annotations.py", "check_doc_tables.py"):
            p = subprocess.run([sys.executable, "-B", str(work / ".agents/hooks" / hook), str(work)], capture_output=True, text=True, encoding="utf-8", errors="replace")
            c.require(p.returncode == 0, f"初始化后 {hook} 失败：{p.stdout.strip()} {p.stderr.strip()}")
        again = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        c.require(again.returncode == 1, "初始化器应拒绝覆盖已初始化项目")


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 and not argv[1].startswith("-") else ".").resolve()
    if not (root / ".agents").is_dir():
        print("目录不是慕斯仓库：缺少 .agents", file=sys.stderr)
        return 1
    if not (root / ".template-version").exists() and not (root / ".template-manifest.json").exists():
        print("已初始化项目（无 .template-version / 模板清单），跳过模板自测。")
        return 0
    checker = Checker()
    version = check_source(root, checker)
    if not checker.failures:
        simulate(root, version, checker)
    return checker.report()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
