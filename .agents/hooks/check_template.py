#!/usr/bin/env python3
"""Cocoa 模板自测。

做两件事：

1. 检查模板仓库仍处于「未初始化」状态：占位符、模板横幅、仓库图标、设计骨架、
   版权人、`.template-version` 与项目专属残留。
2. 把模板复制到临时目录，按 `project-init` 的契约做一次参考初始化，再跑
   初始化后的静态检查，确认新项目不会继承模板说明、版权人、模板图标与占位符。

已初始化的项目缺少 `.template-version`，直接跳过。

用法：
    python .agents/hooks/check_template.py .
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")

EXPECTED_PLACEHOLDERS = {
    "AGENTS.md": [
        "{{PROJECT_NAME}}",
        "{{ONE_LINE_POSITIONING}}",
        "{{PROJECT_TYPE}}",
        "{{USERS}}",
        "{{CORE_OBJECTS}}",
        "{{KEY_CONSTRAINTS}}",
        "{{TECH_STACK_OR_TBD}}",
        "{{VERSION_SOURCE}}",
        "{{DEFAULT_BRANCH}}",
    ],
    "CHANGELOG.md": ["{{INITIAL_VERSION}}", "{{DATE}}"],
    "doc/system-develop/testing-strategy.md": [
        "{{UNIT_TEST_COMMAND}}",
        "{{INTEGRATION_TEST_COMMAND}}",
        "{{E2E_TEST_COMMAND}}",
        "{{PERF_OR_SECURITY_COMMAND}}",
    ],
}

EXPECTED_CSV_HEADERS = {
    "01-data-dictionary.csv": "对象,字段,中文名,类型,长度/约束,必填,默认值,说明",
    "04-permission-matrix.csv": "资源/页面,操作,角色1,角色2,角色3,数据范围,说明",
}

REQUIRED_PATHS = [
    "AGENTS.md",
    "README.md",
    "README_en.md",
    "CHANGELOG.md",
    "LICENSE",
    "CONTRIBUTING.md",
    ".editorconfig",
    ".template-version",
    ".agents/skills/project-init/SKILL.md",
    ".agents/skills/system-design/SKILL.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    "assets/icon.svg",
    "assets/icon-512.png",
    "assets/icon-1024.png",
    "doc/system-design/01-data-dictionary.csv",
    "doc/system-design/02-page-design.md",
    "doc/system-design/03-business-flow.md",
    "doc/system-design/04-permission-matrix.csv",
]

TEMPLATE_GITIGNORE_HEADER = """######################################################################
# Cocoa 模板 .gitignore 基线
#
# 只放与具体技术栈无关的通用忽略项。
# 项目初始化时由 project-init 按项目技术栈追加构建产物与依赖目录，
# 不要把项目专属路径（上传目录、备份目录、本机脚本）加进模板。
######################################################################"""

PROJECT_GITIGNORE_HEADER = """######################################################################
# 示例项目 .gitignore
#
# 通用忽略项在前，项目专属条目追加在后。
######################################################################"""

# 模板基线里不应出现的项目专属残留。
FORBIDDEN_IN_GITIGNORE = ["ruoyi", "rebel.xml", "dump.rdb", "D:/", "/uploadPath/"]

TEMPLATE_CHANGELOG_NOTE = "> 本文件是从 Cocoa 模板创建"

SIMULATED_VALUES = {
    "{{PROJECT_NAME}}": "示例项目",
    "{{ONE_LINE_POSITIONING}}": "示例项目定位",
    "{{PROJECT_TYPE}}": "Web 应用",
    "{{USERS}}": "示例用户",
    "{{CORE_OBJECTS}}": "示例对象",
    "{{KEY_CONSTRAINTS}}": "示例约束",
    "{{TECH_STACK_OR_TBD}}": "示例技术栈",
    "{{VERSION_SOURCE}}": "`VERSION`",
    "{{DEFAULT_BRANCH}}": "`main`",
    "{{UNIT_TEST_COMMAND}}": "pytest",
    "{{INTEGRATION_TEST_COMMAND}}": "pytest -m integration",
    "{{E2E_TEST_COMMAND}}": "npx playwright test",
    "{{PERF_OR_SECURITY_COMMAND}}": "按需执行",
    "{{INITIAL_VERSION}}": "0.1.0",
    "{{DATE}}": date.today().isoformat(),
}


class Checker:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.passed = 0

    def ok(self) -> None:
        self.passed += 1

    def require(self, condition: bool, message: str) -> None:
        if condition:
            self.ok()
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


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def remove_yaml_job(text: str, job: str) -> str:
    """按 2 空格缩进的 job 边界整块删除，保留其余内容。"""
    lines = text.splitlines()
    kept: list[str] = []
    skipping = False
    for line in lines:
        if line == f"  {job}:":
            skipping = True
            continue
        if skipping:
            if line.startswith("  ") and not line.startswith("    "):
                skipping = False
            else:
                continue
        kept.append(line)
    return "\n".join(kept) + ("\n" if text.endswith("\n") else "")


def remove_markdown_section(text: str, heading: str) -> str:
    lines = text.splitlines()
    kept: list[str] = []
    skipping = False
    for line in lines:
        if line.strip() == heading:
            skipping = True
            continue
        if skipping:
            if line.startswith("## "):
                skipping = False
            else:
                continue
        kept.append(line)
    return "\n".join(kept).rstrip("\n") + "\n"


def scan_cocoa(root: Path) -> list[str]:
    """初始化后，除 CHANGELOG 的溯源行外不应再出现 Cocoa。"""
    hits: list[str] = []
    targets = [root / "AGENTS.md", root / "README.md", root / "LICENSE", root / ".gitignore"]
    for directory in ("assets", "doc", ".github", ".agents"):
        targets.extend(sorted((root / directory).rglob("*")))
    for path in targets:
        if not path.is_file() or path.name == "CHANGELOG.md":
            continue
        if path.suffix not in {".md", ".csv", ".yml", ".yaml", ".py", ".txt", ".svg"}:
            continue
        for number, line in enumerate(read_text(path).splitlines(), start=1):
            if "Cocoa" in line:
                hits.append(f"{path.relative_to(root)}:{number}: {line.strip()}")
    return hits


def scan_placeholders(root: Path) -> list[str]:
    """扫描应当保持干净的文档位置；钩子脚本自身含有占位符字面量，不在扫描范围。"""
    hits: list[str] = []
    targets = [
        root / "AGENTS.md",
        root / "README.md",
        root / "README_en.md",
        root / "CHANGELOG.md",
        root / "LICENSE",
    ]
    targets.extend(sorted((root / "doc").rglob("*")))
    targets.extend(sorted((root / ".agents/skills").rglob("*")))
    for path in targets:
        if not path.is_file() or path.suffix not in {".md", ".csv", ".yml", ".yaml", ".py", ".txt"}:
            continue
        for number, line in enumerate(read_text(path).splitlines(), start=1):
            if PLACEHOLDER_RE.search(line):
                hits.append(f"{path.relative_to(root)}:{number}: {line.strip()}")
    return hits


def check_source(root: Path, checker: Checker, version: str) -> None:
    for rel in REQUIRED_PATHS:
        checker.require((root / rel).exists(), f"缺少模板文件：{rel}")

    checker.require(
        re.fullmatch(r"\d+\.\d+\.\d+", version) is not None,
        f".template-version 不是语义化版本：{version!r}",
    )

    for rel, placeholders in EXPECTED_PLACEHOLDERS.items():
        path = root / rel
        text = read_text(path) if path.exists() else ""
        for token in placeholders:
            checker.require(token in text, f"{rel} 缺少模板占位符 {token}")

    readme = read_text(root / "README.md")
    readme_en = read_text(root / "README_en.md")
    checker.require("模板仓库" in readme and "Cocoa" in readme, "README.md 不是 Cocoa 模板说明")
    checker.require(
        "Template repository" in readme_en and "Cocoa" in readme_en,
        "README_en.md 不是 Cocoa 模板说明",
    )
    checker.require('src="assets/icon.svg"' in readme, "README.md 未引用仓库图标")
    checker.require('src="assets/icon.svg"' in readme_en, "README_en.md 未引用仓库图标")

    changelog = read_text(root / "CHANGELOG.md")
    checker.require(TEMPLATE_CHANGELOG_NOTE in changelog, "CHANGELOG.md 缺少模板说明引用块")
    checker.require("SpeakingBottle" in read_text(root / "LICENSE"), "LICENSE 版权人不是模板作者")

    for name, header in EXPECTED_CSV_HEADERS.items():
        path = root / "doc/system-design" / name
        first_line = read_text(path).splitlines()[0] if path.exists() else ""
        checker.require(first_line == header, f"{name} 表头不是模板骨架：{first_line!r}")

    gitignore = read_text(root / ".gitignore")
    for marker in FORBIDDEN_IN_GITIGNORE:
        checker.require(marker not in gitignore, f".gitignore 混入项目专属条目：{marker}")
    checker.require(
        TEMPLATE_GITIGNORE_HEADER in gitignore, ".gitignore 缺少模板基线说明"
    )


def simulate_initialization(root: Path, dest: Path, version: str) -> None:
    shutil.copytree(
        root,
        dest,
        ignore=shutil.ignore_patterns(".git", "__pycache__", ".claude", ".pytest_cache"),
    )

    agents = read_text(dest / "AGENTS.md")
    agents = re.sub(r"<!-- project-init:.*?-->", "", agents, flags=re.DOTALL)
    for token, value in SIMULATED_VALUES.items():
        agents = agents.replace(token, value)
    write_text(dest / "AGENTS.md", agents)

    testing = dest / "doc/system-develop/testing-strategy.md"
    text = read_text(testing)
    for token, value in SIMULATED_VALUES.items():
        text = text.replace(token, value)
    write_text(testing, text)

    changelog_path = dest / "CHANGELOG.md"
    changelog = read_text(changelog_path)
    changelog = "\n".join(
        line for line in changelog.splitlines() if not line.startswith(TEMPLATE_CHANGELOG_NOTE)
    )
    changelog = changelog.replace("{{INITIAL_VERSION}}", "0.1.0").replace(
        "{{DATE}}", date.today().isoformat()
    )
    changelog = changelog.replace(
        "- 项目初始化。",
        f"- 项目初始化。\n- 基于 [Cocoa](https://github.com/SpeakingBottle/Cocoa) v{version} 初始化。",
    )
    write_text(changelog_path, changelog + "\n")

    license_path = dest / "LICENSE"
    write_text(license_path, read_text(license_path).replace("SpeakingBottle", "Example Team"))

    write_text(
        dest / "README.md",
        "# 示例项目\n\n示例项目定位。\n\n## 快速开始\n\n1. `TODO`\n",
    )
    (dest / "README_en.md").unlink(missing_ok=True)
    (dest / ".template-version").unlink(missing_ok=True)
    shutil.rmtree(dest / ".agents/skills/project-init", ignore_errors=True)

    # 模板专属文件与配置
    (dest / "CONTRIBUTING.md").unlink(missing_ok=True)
    shutil.rmtree(dest / ".github/ISSUE_TEMPLATE", ignore_errors=True)
    (dest / ".agents/hooks/check_template.py").unlink(missing_ok=True)

    # 模板品牌图标
    assets_dir = dest / "assets"
    for name in ("icon.svg", "icon-512.png", "icon-1024.png"):
        (assets_dir / name).unlink(missing_ok=True)
    if assets_dir.exists() and not any(assets_dir.iterdir()):
        assets_dir.rmdir()

    ci_path = dest / ".github/workflows/ci.yml"
    write_text(ci_path, remove_yaml_job(read_text(ci_path), "template-selftest"))

    hooks_readme = dest / ".agents/hooks/README.md"
    hooks_text = remove_markdown_section(read_text(hooks_readme), "## check_template.py")
    hooks_text = hooks_text.replace(
        "命中或自测失败即红；修复后重新提交。`template-selftest` job 另外执行\n"
        "`python .agents/hooks/check_template.py .`。",
        "命中或自测失败即红；修复后重新提交。",
    )
    write_text(hooks_readme, hooks_text)

    gitignore_path = dest / ".gitignore"
    gitignore = read_text(gitignore_path)
    assert TEMPLATE_GITIGNORE_HEADER in gitignore, ".gitignore 缺少模板基线说明"
    write_text(
        gitignore_path,
        gitignore.replace(TEMPLATE_GITIGNORE_HEADER, PROJECT_GITIGNORE_HEADER),
    )


def check_initialized(root: Path, dest: Path, checker: Checker, version: str) -> None:
    hits = scan_placeholders(dest)
    checker.require(not hits, "初始化后仍有占位符：\n    " + "\n    ".join(hits[:5]))

    readme = read_text(dest / "README.md")
    checker.require("Cocoa" not in readme, "初始化后的 README 仍包含 Cocoa 模板内容")
    checker.require(not (dest / "README_en.md").exists(), "初始化后 README_en.md 未删除")
    checker.require(
        "SpeakingBottle" not in read_text(dest / "LICENSE"),
        "初始化后 LICENSE 仍保留模板作者",
    )
    checker.require(not (dest / ".template-version").exists(), "初始化后 .template-version 未删除")
    checker.require(
        not (dest / ".agents/skills/project-init").exists(),
        "初始化后 project-init 技能未删除",
    )
    checker.require(
        not (dest / "CONTRIBUTING.md").exists(), "初始化后 CONTRIBUTING.md 未删除"
    )
    checker.require(
        not (dest / ".github/ISSUE_TEMPLATE").exists(),
        "初始化后 ISSUE_TEMPLATE 未删除",
    )
    checker.require(
        not (dest / ".agents/hooks/check_template.py").exists(),
        "初始化后 check_template.py 未删除",
    )
    for name in ("icon.svg", "icon-512.png", "icon-1024.png"):
        checker.require(
            not (dest / "assets" / name).exists(),
            f"初始化后模板图标未删除：assets/{name}",
        )
    checker.require(
        "template-selftest" not in read_text(dest / ".github/workflows/ci.yml"),
        "初始化后 CI 仍保留 template-selftest job",
    )
    checker.require(
        "check_template" not in read_text(dest / ".agents/hooks/README.md"),
        "初始化后钩子文档仍提到 check_template",
    )
    checker.require(
        "Cocoa" not in read_text(dest / ".gitignore"),
        "初始化后 .gitignore 仍包含 Cocoa",
    )

    cocoa_hits = scan_cocoa(dest)
    checker.require(
        not cocoa_hits, "初始化后仍有 Cocoa 内容：\n    " + "\n    ".join(cocoa_hits[:5])
    )

    changelog = read_text(dest / "CHANGELOG.md")
    checker.require("## [0.1.0]" in changelog, "初始化后 CHANGELOG 缺少初始版本节")
    checker.require(
        f"基于 [Cocoa](https://github.com/SpeakingBottle/Cocoa) v{version} 初始化" in changelog,
        "初始化后 CHANGELOG 缺少模板溯源条目",
    )
    checker.require(
        TEMPLATE_CHANGELOG_NOTE not in changelog,
        "初始化后 CHANGELOG 仍保留模板说明",
    )

    for script in ("check_version_annotations.py", "check_doc_tables.py"):
        result = subprocess.run(
            [sys.executable, str(dest / ".agents/hooks" / script), str(dest)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        checker.require(
            result.returncode == 0,
            f"初始化后 {script} 未通过：{(result.stdout + result.stderr).strip()[:400]}",
        )


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    version_path = root / ".template-version"

    if not version_path.exists():
        readme = root / "README.md"
        still_template = readme.exists() and "Cocoa" in read_text(readme)
        if still_template:
            print(
                "README.md 仍在介绍 Cocoa 模板，但缺少 .template-version；"
                "模板仓库被破坏或尚未完成初始化。",
                file=sys.stderr,
            )
            return 1
        print("不是模板仓库（缺少 .template-version），跳过模板自测。")
        return 0

    version = read_text(version_path).strip()
    checker = Checker()
    check_source(root, checker, version)

    with tempfile.TemporaryDirectory(prefix="cocoa-selftest-") as tmp:
        dest = Path(tmp) / "project"
        simulate_initialization(root, dest, version)
        check_initialized(root, dest, checker, version)

    return checker.report()


if __name__ == "__main__":
    sys.exit(main())
