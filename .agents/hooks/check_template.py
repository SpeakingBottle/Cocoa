#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""慕斯后台管理领域模板自测。

未初始化（`.template-version` 存在）时：
1. 校验模板源状态：版本一致、初始化技能/收尾器/模板资产/钩子齐全、默认品牌仍属于慕斯；
2. 把仓库复制到临时目录，校验缺少起始版本或无法识别的输入会被拒绝且不写入；验证 1.0、
   v1.0.0 等常见版本写法会被规范化，再以用户确认的起始版本运行 project-init 的品牌初始化器，
   模拟新项目「杏子 / Apricot」，断言品牌与路径改名、项目起始版本写入产品元数据但不改动
   模板版本、CHANGELOG 重置、旧品牌不残留、钩子检查通过；
3. 再运行初始化收尾器：先断言预检不写入，再断言生成项目专属 README/AGENTS/
   更新说明/Issue 与 PR 模板/实现指南与测试骨架、界面文案替换、示例设计归档、待办骨架、
   模板入口与 CI 任务清理、操作指南功能保留且仅示例工单章节移除、模板自身历史归档不继承、
   残留为零、钩子与静态契约通过、重复收尾被拒绝。
4. 追加 `--with-build` 时，对收尾后的临时项目真实执行后端 Maven 测试并打包、
   前端 npm ci、ESLint、类型门禁与生产构建，证明生成物不是只在源码扫描层面通过。
   该构建冒烟耗时较长，日常本地自测默认不跑；CI 的 template-selftest 始终显式启用。
已初始化项目（缺少 .template-version 且无模板清单）直接跳过。
退出码：0 通过或跳过；1 自测失败。
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORE = shutil.ignore_patterns(".git", "node_modules", "target", "dist", "__pycache__", ".pytest_cache", ".playwright-mcp")
# 仅保留“新项目从零开始”的记录与设计骨架；共享活文档直接来自根仓库，不再维护整篇副本。
ASSETS = [
    "releaseNotes.ts.tmpl", "implementation-guide.md.tmpl", "test-report.md.tmpl",
    "system-design_README.md.tmpl", "system-design_02-page-design.md.tmpl", "system-design_03-business-flow.md.tmpl",
    "examples_demo-ticket_README.md.tmpl",
]
# 这些活文档已收归根仓库单一同源，收尾器只做原地派生；整篇副本若回归会使口径再次分叉。
RETIRED_ASSETS = [
    "AGENTS.md.tmpl", "README.md.tmpl", "project-development.md.tmpl", "testing-strategy.md.tmpl",
    "deployment.md.tmpl", "local-rebuild.md.tmpl", "regression-checklist.md.tmpl", "go-live-checklist.md.tmpl",
    "e2e_README.md.tmpl", "PULL_REQUEST_TEMPLATE.md.tmpl", "bug_report.yml.tmpl", "feature_request.yml.tmpl",
]
SHARED_DOCS = [
    "AGENTS.md", "README.md", "doc/system-develop/project-development.md", "doc/system-develop/testing-strategy.md",
    "doc/system-develop/deployment.md", "doc/system-develop/local-rebuild.md", "doc/system-develop/regression-checklist.md",
    "doc/system-develop/go-live-checklist.md", "e2e/README.md", ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml", ".github/ISSUE_TEMPLATE/feature_request.yml",
]
REQUIRED = [
    ".template-version", ".template-manifest.json", "AGENTS.md", "README.md", "CHANGELOG.md", "LICENSE",
    ".agents/skills/project-init/SKILL.md", ".agents/skills/project-init/scripts/init_project.py",
    ".agents/skills/project-init/scripts/finalize_project.py",
    ".agents/skills/system-design/SKILL.md", ".agents/skills/local-dev-runbook/SKILL.md", ".agents/skills/leader-code-review/SKILL.md",
    ".agents/hooks/check_version_annotations.py", ".agents/hooks/check_doc_tables.py", ".agents/hooks/test_check_version_annotations.py",
    ".github/workflows/ci.yml", "e2e/run.py", "backend/sql/mousse_v0.1.0.sql",
    "deploy/target.local.env.example",
    "doc/history-version/implementation-guide", "doc/history-version/test-report",
    "doc/system-develop/project-development.md", "doc/system-develop/testing-strategy.md",
    "doc/system-develop/regression-checklist.md", "doc/system-develop/local-rebuild.md",
    "doc/system-develop/deployment.md", "doc/system-develop/go-live-checklist.md",
] + [f".agents/skills/project-init/assets/{name}" for name in ASSETS]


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
    for retired in RETIRED_ASSETS:
        c.require(not (root / ".agents/skills/project-init/assets" / retired).exists(), f"已收归根文档的整篇模板不应回归：{retired}")
    version = text(root / ".template-version").strip()
    c.require(re.fullmatch(r"\d+\.\d+\.\d+", version) is not None, f".template-version 不是语义化版本：{version!r}")
    manifest = json.loads(text(root / ".template-manifest.json") or "{}")
    c.require(manifest.get("template") == "Mousse", "模板清单 template 不是 Mousse")
    c.require(manifest.get("defaults", {}).get("zhName") == "慕斯", "模板清单缺少默认中文名")
    c.require(manifest.get("defaults", {}).get("enName") == "Mousse", "模板清单缺少默认英文名")
    c.require(manifest.get("finalizer") == ".agents/skills/project-init/scripts/finalize_project.py", "模板清单缺少初始化收尾器入口")
    c.require((root / str(manifest.get("finalizer", ""))).is_file(), "模板清单指向的初始化收尾器不存在")
    found = versions(root)
    c.require(set(found.values()) == {version}, f"模板版本与产品元数据不一致：{found} / {version!r}")
    c.require("SpeakingBottle" in text(root / "LICENSE"), "模板 LICENSE 版权人不是模板作者")
    changelog = text(root / "CHANGELOG.md")
    c.require(changelog.startswith("# 变更日志"), "CHANGELOG.md 不是中文变更日志")
    c.require("慕斯模板自身" in changelog, "CHANGELOG.md 缺少模板自身说明")
    readme = text(root / "README.md")
    c.require("后台管理" in readme and ("领域模板" in readme or "项目模板" in readme), "README 未说明后台领域模板定位")
    c.require("project-init" in readme, "README 未说明从模板派生新项目的初始化方式")
    c.require(
        '<p align="center"><img src="frontend/src/assets/logo/logo.svg" width="104" height="104" alt="慕斯 Mousse 系统图标"></p>' in readme
        and (root / "frontend/src/assets/logo/logo.svg").is_file(),
        "README 未展示可用的慕斯系统图标",
    )
    c.require(
        "## 开发工作流" in readme
        and "[AGENTS.md](AGENTS.md)" in readme
        and "唯一真源" in readme
        and "人工复核 → 全面审查 → 系统部署 → 版本归档 → 版本发布" in readme
        and "feature/vX.Y.Z" not in readme
        and "git push origin --delete" not in readme,
        "README 开发工作流应只作导航摘要并指向 AGENTS.md 唯一真源，不复制分支与发布步骤",
    )
    for rel in (
        "doc/system-develop/project-development.md",
        "doc/system-develop/deployment.md",
        "doc/system-develop/testing-strategy.md",
        "doc/system-develop/regression-checklist.md",
        "doc/system-develop/go-live-checklist.md",
        ".github/PULL_REQUEST_TEMPLATE.md",
    ):
        doc = text(root / rel)
        c.require("AGENTS.md" in doc and "git push origin --delete" not in doc, f"{rel} 应引用 AGENTS.md 工作流真源，不复制分支清理命令")
    c.require("NOTICE" not in readme, "README 仍引用已移除的 NOTICE")
    c.require("### 系统截图" in readme, "README 缺少系统截图展示区")
    for shot in ("home.png", "demo-ticket.png", "theme-amber.png", "theme-indigo-dark.png", "operation-guide.png"):
        c.require((root / "doc/images/screenshots" / shot).is_file(), f"README 系统截图缺失：{shot}")
    agents = text(root / "AGENTS.md")
    stage_headings = (
        "### 4. 人工复核（硬性门禁）",
        "### 5. 全面审查",
        "### 6. 系统部署（全面审查通过后，针对已确认目标）",
        "### 7. 版本归档",
        "### 8. 版本发布（归档后自动执行，无需另行授权）",
    )
    c.require(
        all(heading in agents for heading in stage_headings)
        and [agents.index(heading) for heading in stage_headings] == sorted(agents.index(heading) for heading in stage_headings)
        and "全面审查通过后紧接系统部署" in agents
        and "删除本次已合入的本地及远端版本分支" in agents
        and "分支清理（发布最后一步）" in agents and "创建 Pull Request" in agents and "通过 PR 合入" in agents
        and "git push origin --delete" in agents
        and "远端功能分支不自动删除" not in agents
        and "### 任务完成定义（DoD）" not in agents
        and "## ⑥ 安全与发布红线" not in agents,
        "AGENTS.md 工作流顺序应为人工复核 → 全面审查 → 系统部署 → 版本归档 → 版本发布，且不含任务完成定义与安全红线",
    )
    c.require("vX.Y.Z-Mousse" in agents and "vX.Y.Z-Cocoa" in agents and "按模板二选一" in agents, "根 AGENTS.md 未注明按模板二选一的发布标签格式")
    gitignore = text(root / ".gitignore")
    c.require(not re.search(r"(?m)^\s*\.agents/?\s*$", gitignore), ".gitignore 忽略了整个 .agents 目录")
    c.require((root / ".agents/skills/project-init/SKILL.md").exists(), "project-init 技能缺失")
    avatar = root / "frontend/src/assets/images/profile.jpg"
    avatar_bytes = avatar.read_bytes() if avatar.is_file() else b""
    c.require(avatar.is_file() and avatar.stat().st_size > 10_000 and avatar_bytes[:3] == b"\xff\xd8\xff", "模板默认头像 profile.jpg 缺失或不是有效 JPEG")
    c.require(b"Exif\x00\x00" not in avatar_bytes and b"http://ns.adobe.com/xap" not in avatar_bytes, "模板默认头像 profile.jpg 携带 EXIF/XMP 元数据")
    c.require(not (root / "frontend/src/assets/images/pay.png").exists(), "模板仍包含无引用的历史收款码 pay.png")
    c.require((root / "deploy/target.local.env.example").is_file() and not (root / "deploy/target.local.env").exists(), "模板源应只有部署目标占位示例，不应提交真实本机档案")
    return version


def scan_old_brand(root: Path, tokens: list[str]) -> list[str]:
    hits: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        # 模板自身的已归档版本报告保留当时品牌，是历史证据；收尾时会从生成项目中清理，由 simulate_finalize 单独断言。
        if rel.startswith((".agents/", "doc/history-version/")) or rel == "CHANGELOG.md" or any(part in {".git", "node_modules", "target", "dist"} for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() not in {".md", ".csv", ".txt", ".java", ".xml", ".yml", ".yaml", ".properties", ".sql", ".json", ".ts", ".tsx", ".js", ".cjs", ".vue", ".scss", ".css", ".html", ".svg", ".sh", ".ps1", ".conf", ".cnf", ".example", ".gitignore", ".editorconfig"} and path.name not in {"Dockerfile", ".gitignore", ".gitattributes", ".dockerignore"}:
            continue
        content = text(path)
        for token in tokens:
            if token in content:
                hits.append(f"{rel}: 仍含模板默认品牌 {token!r}")
                break
    return hits


RESIDUE_EXTS = {
    ".md", ".csv", ".txt", ".py", ".java", ".xml", ".yml", ".yaml", ".properties", ".sql", ".json",
    ".ts", ".tsx", ".js", ".jsx", ".cjs", ".vue", ".scss", ".css", ".html", ".svg", ".sh", ".ps1",
    ".example", ".conf", ".cnf", ".dockerignore", ".editorconfig", ".gitattributes", ".gitignore", ".gitkeep",
}
MECHANISM_PATTERNS = [
    r"project-init", r"check_template", r"template-selftest", r"\.template-(?:version|manifest)",
    r"init_project\.py", r"finalize_project\.py", r"模板源", r"模板自身", r"模板默认", r"模板增量",
    r"模板自测", r"模板初始化", r"模板专属", r"本模板", r"模板仓库", r"模板贡献", r"模板使用",
    r"模板只", r"模板会", r"模板专用", r"初始化自测", r"初始化器", r"派生项目", r"派生新",
]


def scan_final_residue(root: Path) -> list[str]:
    """收尾后独立复扫：除 CHANGELOG 溯源外不得有旧品牌；治理文档/脚本不得再有模板机制。"""
    hits: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel == "CHANGELOG.md" or any(part in {".git", "node_modules", "target", "dist", "__pycache__"} for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() not in RESIDUE_EXTS and path.name not in {"LICENSE", "Dockerfile", ".env.example", ".env.development", ".env.production", ".env.staging"}:
            continue
        content = text(path)
        for token in ("慕斯", "Mousse", "MOUSSE", "mousse", "SpeakingBottle"):
            if token in content:
                hits.append(f"{rel}: 收尾后仍含模板品牌 {token!r}")
                break
        governance = rel in {"README.md", "AGENTS.md"} or rel.startswith((".agents/", ".github/", "doc/", "e2e/"))
        if governance:
            for pattern in MECHANISM_PATTERNS:
                if re.search(pattern, content):
                    hits.append(f"{rel}: 收尾后仍含模板机制 {pattern!r}")
                    break
    return hits


def run_python(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return subprocess.run([sys.executable, "-B", str(script), *args], env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")


def simulate_finalize(work: Path, template_version: str, project_version: str, c: Checker) -> None:
    finalizer = work / ".agents/skills/project-init/scripts/finalize_project.py"
    # 收尾后 work 内的脚本会按设计消失；保留一份到临时目录外侧，用于验证重复收尾被拒绝。
    repeat_finalizer = work.parent / "finalize-repeat-check.py"
    shutil.copyfile(finalizer, repeat_finalizer)
    cmd = [
        sys.executable, "-B", str(finalizer), "--root", str(work),
        "--summary", "面向社区运营团队的活动筹备与协作后台",
        "--tagline", "让每一次活动，都有清晰的流程与记录",
        "--release-date", "2030-01-02",
        "--deploy-target", "server", "--deploy-host", "203.0.113.10", "--deploy-ssh-port", "2222",
        "--deploy-ssh-user", "deployer", "--deploy-ssh-key-ref", "~/.ssh/apricot_deploy",
        "--deploy-domain", "deploy.example.test", "--deploy-runtime", "docker-compose", "--deploy-dir", "/opt/apricot",
    ]
    before_readme = text(work / "README.md")
    before_state = text(work / ".agents/skills/project-init/.init-state.json")
    probe = [
        sys.executable, "-B", str(finalizer), "--root", str(work),
        "--summary", "面向社区运营团队的活动筹备与协作后台",
        "--tagline", "让每一次活动，都有清晰的流程与记录", "--release-date", "2030-01-02",
    ]
    for label, extra, needle in (
        ("私钥正文", ["--deploy-target", "server", "--deploy-ssh-key-ref", "-----BEGIN OPENSSH " + "PRIVATE KEY-----"], "看起来包含密钥/令牌正文"),
        ("非 server 状态携带主机", ["--deploy-target", "none", "--deploy-host", "203.0.113.10"], "只有 --deploy-target server"),
        ("非法 SSH 端口", ["--deploy-target", "server", "--deploy-ssh-port", "70000"], "1–65535"),
        ("域名混入协议", ["--deploy-target", "server", "--deploy-domain", "https://example.com"], "域名或主机名"),
    ):
        rejected = subprocess.run(probe + extra, capture_output=True, text=True, encoding="utf-8", errors="replace")
        c.require(rejected.returncode == 1 and needle in rejected.stderr, f"部署访谈非法输入未被拒绝：{label}")
        c.require(text(work / "README.md") == before_readme and text(work / ".agents/skills/project-init/.init-state.json") == before_state and not (work / "deploy/target.local.env").exists(), f"部署访谈被拒绝后仍写入内容：{label}")
    preflight = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    c.require(preflight.returncode == 0, f"收尾预检失败：{preflight.stderr.strip() or preflight.stdout.strip()}")
    c.require(text(work / "README.md") == before_readme and text(work / ".agents/skills/project-init/.init-state.json") == before_state, "收尾预检不应写入任何文件")
    c.require(not (work / "deploy/target.local.env").exists(), "收尾预检不应生成本机部署目标档案")
    if preflight.returncode != 0:
        return
    applied = subprocess.run(cmd + ["--apply"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    c.require(applied.returncode == 0, f"收尾写入失败：{applied.stderr.strip() or applied.stdout.strip()}")
    if applied.returncode != 0:
        return

    # 一次性入口、模板状态与 CI 模板任务彻底移除。
    c.require(not (work / ".agents/skills/project-init").exists(), "收尾后仍保留 project-init 技能目录")
    c.require(not (work / ".agents/hooks/check_template.py").exists(), "收尾后仍保留 check_template.py")
    c.require(not (work / ".template-version").exists() and not (work / ".template-manifest.json").exists(), "收尾后仍保留模板状态文件")
    c.require(not (work / ".github/ISSUE_TEMPLATE/config.yml").exists(), "收尾后仍保留模板 Issue 外链配置")
    hooks_readme = text(work / ".agents/hooks/README.md")
    c.require("check_template" not in hooks_readme and "check_version_annotations.py" in hooks_readme and "check_doc_tables.py" in hooks_readme, "钩子说明未只移除模板自测小节")
    ci = text(work / ".github/workflows/ci.yml")
    c.require(all(token not in ci for token in ("template-selftest", "check_template", "project-init", ".template-version", "慕斯", "模板自身")), "CI 仍引用模板专用任务、脚本或状态")
    c.require("repo-gate:" in ci and "backend:" in ci and "frontend:" in ci and "hygiene:" in ci, "收尾后 CI 主体任务缺失")

    # 示例模块在收尾时清理；首页与通用操作指南保留，仅删除指南中的示例工单章节。
    for gone in (
        "backend/ruoyi-demo", "frontend/src/views/demo", "frontend/src/api/demo", "frontend/src/types/api/demo",
        "frontend/src/views/guide/demo.ts", "doc/images/screenshots", f"backend/sql/apricot_v{project_version}.sql", "e2e/demo_ticket_lifecycle.py",
        "e2e/native_baseline_lifecycle.py",
    ):
        c.require(not (work / gone).exists(), f"收尾后仍保留示例模块或示例资产：{gone}")
    c.require((work / "frontend/src/views/guide/index.vue").is_file() and (work / "frontend/src/views/guide/content.ts").is_file(), "收尾后操作指南页面或内容被误删")
    project_guide = text(work / "frontend/src/views/guide/content.ts")
    c.require(all(token in project_guide for token in ("一、使用前须知", "二、外观与主题", "三、首页与快捷入口", "四、系统管理", "五、个人中心与常见问题")), "收尾后的操作指南缺少保留的通用章节或章号未顺延")
    c.require(all(token not in project_guide for token in ("demoGuideChapters", "示例工单", "示例角色", "'demo'", "B0002")), "收尾后的操作指南仍残留示例工单章节或其引用")
    c.require("默认不会弹出修改密码提示" in project_guide, "操作指南未说明默认不弹出改密提示")
    project_guide_page = text(work / "frontend/src/views/guide/index.vue")
    c.require("ApricotGuide" in project_guide_page and "ApricotEmpty" in project_guide_page and "Mousse" not in project_guide_page and "系统操作指南" in project_guide_page, "操作指南页面未随新品牌保留或仍含模板命名")
    project_navbar = text(work / "frontend/src/layout/components/Navbar.vue")
    c.require(all(token in project_navbar for token in ("操作指南", "openGuide", "guide-entry")), "收尾后顶栏操作指南入口缺失")
    baseline_path = work / "backend/sql/ry_20260417.sql"
    baseline = text(baseline_path)
    seed_lines = lambda table: [line.strip() for line in baseline.splitlines() if line.strip().lower().startswith(f"insert into {table} values")]
    users = seed_lines("sys_user")
    depts = seed_lines("sys_dept")
    roles = seed_lines("sys_role")
    require = c.require
    require(len(users) == 1 and "'B0001'" in users[0] and "'杏子'" in users[0], "初始化收尾后基线应只保留超级管理员 B0001（杏子），清除全部示例用户")
    require(len(roles) == 1 and "'admin'" in roles[0], "初始化收尾后基线应只保留超级管理员角色，清除普通/示例角色")
    require(len(depts) == 1 and depts[0].startswith("insert into sys_dept values(100,") and "'杏子科技'" in depts[0], "初始化收尾后基线应只保留根部门（杏子科技）")
    require(seed_lines("sys_user_role") == ["insert into sys_user_role values ('1', '1');"], "初始化收尾后只保留管理员角色绑定")
    require(not seed_lines("sys_role_menu"), "初始化收尾后基线不应保留普通/示例角色的菜单授权")
    require("insert into sys_employee_sequence values ('employee_id', 2, sysdate());" in baseline, "初始化收尾后默认工号序列应归位到 B0002")
    require(all(token not in baseline for token in ("'B0002'", "'B0003'", "'B0004'", "'张三'", "'李四'", "'王五'", "'demo_manager'", "'demo_handler'", "'demo_requester'")), "初始化收尾后基线仍残留注入的示例用户、角色或部门数据")
    c.require("ruoyi-demo" not in text(work / "backend/pom.xml"), "父 POM 仍登记 ruoyi-demo")
    c.require("ruoyi-demo" not in text(work / "backend/ruoyi-admin/pom.xml"), "启动模块 POM 仍依赖已清理的 ruoyi-demo")
    c.require("demo/ticket" not in text(work / "frontend/src/types/api/index.ts"), "类型出口仍导出示例工单")
    c.require("ruoyi-demo" not in text(work / "deploy/backend/Dockerfile"), "后端镜像仍复制示例模块")
    compose_text = text(work / "deploy/docker-compose.yml")
    c.require("/initdb.d/03-" not in compose_text and "两份脚本" in compose_text, "Compose 仍挂载或描述示例 SQL")
    run_py = text(work / "e2e/run.py")
    c.require("demo_ticket_lifecycle" not in run_py and "LOCAL_SUITE = []" in run_py, "e2e 入口仍登记示例场景")
    router_text = text(work / "frontend/src/router/index.ts")
    c.require("/guide" in router_text and "Guide" in router_text and "views/guide/index.vue" in router_text, "收尾后未保留操作指南路由")
    navbar_text = text(work / "frontend/src/layout/components/Navbar.vue")
    c.require(all(token in navbar_text for token in ("操作指南", "openGuide", "guide-entry")), "收尾后顶栏未保留操作指南入口")
    c.require((work / "frontend/src/views/index.vue").is_file(), "首页不应在初始化收尾时被删除")
    for archive_dir in ("doc/history-version/implementation-guide", "doc/history-version/test-report"):
        archive_path = work / archive_dir
        c.require(archive_path.is_dir() and not any(p.is_file() for p in archive_path.iterdir()), f"收尾后不应继承模板自身历史归档：{archive_dir}")

    # 项目专属治理文档与用户说明。
    readme = text(work / "README.md")
    c.require('<h1 align="center">杏子 · Apricot</h1>' in readme and '<img src="frontend/src/assets/logo/logo.svg" width="104" height="104" alt="杏子 Apricot 系统图标">' in readme and "面向社区运营团队的活动筹备与协作后台" in readme and "让每一次活动，都有清晰的流程与记录" in readme, "README 未生成新项目图标、身份、定位或品牌语")
    c.require("初始化待办" in readme and "原创品牌资产" in readme and "finalize_project.py" not in readme, "README 缺少待办或仍提到已删除的初始化脚本")
    c.require("### 系统截图" not in readme and "doc/images/screenshots" not in readme, "根仓库的系统截图不应进入派生项目 README")
    c.require("apricot_v0.1.0.sql" not in readme and "apricot-mysql" in readme and "Copyright (c) 2030 Example Maintainer" in readme, "README 仍提示例 SQL 或 Compose/版权未使用新项目身份")
    agents = text(work / "AGENTS.md")
    c.require(agents.startswith("# AGENTS.md · 杏子（Apricot）\n") and "是面向社区运营团队的活动筹备与协作后台" in agents, "AGENTS.md 未按访谈定位生成")
    c.require(
        "### 4. 人工复核（硬性门禁）" in agents
        and "### 任务完成定义（DoD）" not in agents
        and "## ⑥ 安全与发布红线" not in agents,
        "生成项目 AGENTS.md 缺少人工复核硬门禁，或仍含任务完成定义/安全与发布红线",
    )
    c.require("doc/system-design/" in agents and "doc/system-design/04-permission-matrix.csv" in agents and "demo-ticket" not in agents, "生成项目 AGENTS.md 未指向正式设计真源或仍带示例模块说明")
    c.require("project-init" not in agents and "模板自身" not in agents, "AGENTS.md 仍残留模板入口说明")
    c.require("的集成分支是自己的 `main`" in agents and "合回杏子的 `main`" in agents, "生成项目 AGENTS.md 未明确使用自己的 main 分支")
    generated_stage_headings = (
        "### 4. 人工复核（硬性门禁）",
        "### 5. 全面审查",
        "### 6. 系统部署（全面审查通过后，针对已确认目标）",
        "### 7. 版本归档",
        "### 8. 版本发布（归档后自动执行，无需另行授权）",
    )
    c.require(
        all(heading in agents for heading in generated_stage_headings)
        and [agents.index(heading) for heading in generated_stage_headings] == sorted(agents.index(heading) for heading in generated_stage_headings)
        and "全面审查通过后紧接系统部署" in agents
        and "系统部署不等于版本发布" in agents
        and "发布脚本不执行真实服务器部署" in agents
        and "删除本次已合入的本地及远端版本分支" in agents
        and "分支清理（发布最后一步）" in agents and "创建 Pull Request" in agents and "通过 PR 合入" in agents
        and "git push origin --delete" in agents
        and "远端功能分支不自动删除" not in agents,
        "生成项目 AGENTS.md 的阶段顺序应正确并区分部署与发布，且包含本地与远端版本分支清理规则",
    )
    c.require("初始化访谈记录：已有可用服务器" in agents and "deploy/target.local.env" in agents and "没有服务器信息、目标未确定或用户未要求部署时" in agents, "生成项目 AGENTS.md 未写入部署访谈状态或安全边界")
    c.require("自动化门禁" in agents and "testing-strategy.md" in agents and "tech-debt.md" not in agents and "技术债" not in agents, "生成项目 AGENTS.md 仍引用已删除的债务文档或缺少质量水位入口")
    c.require(not (work / "CONTRIBUTING.md").exists(), "收尾后不应再生成 CONTRIBUTING.md")
    c.require(not (work / "doc/README.md").exists(), "收尾后不应生成独立文档索引，导航统一放在 AGENTS.md")
    c.require(not (work / "doc/system-develop/tech-debt.md").exists() and not any("tech-debt" in p.name for p in (work / "doc/system-develop").iterdir()), "收尾后不应保留或继承独立债务台账")
    c.require(
        "## 开发工作流" in readme and "## 质量门禁" in readme
        and "[AGENTS.md](AGENTS.md)" in readme and "唯一真源" in readme
        and "人工复核 → 全面审查 → 系统部署 → 版本归档 → 版本发布" in readme
        and "feature/vX.Y.Z" not in readme and "git push origin --delete" not in readme,
        "生成项目 README 应只保留工作流导航摘要并指向 AGENTS.md 唯一真源，不复制分支与发布步骤",
    )
    c.require("## 部署目标" in readme and "已有可用服务器" in readme and "当前尚未执行真实部署" in readme.split("## 部署目标", 1)[1].split("## 快速开始", 1)[0], "生成项目 README 未记录部署访谈状态或误称已部署")
    profile = text(work / "deploy/target.local.env")
    c.require(all(token in profile for token in ("DEPLOY_TARGET=server", "DEPLOY_HOST=203.0.113.10", "DEPLOY_SSH_PORT=2222", "DEPLOY_SSH_USER=deployer", "DEPLOY_SSH_KEY_REF=~/.ssh/apricot_deploy", "DEPLOY_DOMAIN=deploy.example.test", "DEPLOY_RUNTIME=docker-compose", "DEPLOY_DIR=/opt/apricot", "当前尚未执行真实部署")), "本机部署目标档案未按访谈写入非敏感字段或误称已部署")
    c.require("DEPLOY_TARGET=undecided" in text(work / "deploy/target.local.env.example") and "target.local.env" in text(work / "deploy/.gitignore") and "deploy/target.local.env" in text(work / ".dockerignore"), "受跟踪占位档案、git 忽略或 Docker 构建排除未同步")
    generated_deployment = text(work / "doc/system-develop/deployment.md")
    c.require("apricot-mysql" in generated_deployment and "已有可用服务器" in generated_deployment and "AGENTS.md" in generated_deployment and generated_deployment.count("本手册不复制") >= 1 and "init:" not in generated_deployment, "生成的部署手册未使用项目身份、未写入访谈状态、未引用工作流真源或残留初始化标记")
    c.require("tech-debt" not in generated_deployment and "技术债" not in generated_deployment, "生成的部署手册仍引用债务台账")
    generated_testing = text(work / "doc/system-develop/testing-strategy.md")
    c.require("质量基线（以实测为准）" in generated_testing and "实测计数与证据只写入" in generated_testing and all(token not in generated_testing for token in ("40 项", "47 项", "247", "LOCAL_SUITE = []", "初始化生成")), "生成项目的测试策略未使用通用质量基线或仍抄用基座实例计数")
    c.require("`doc/vX.Y.Z-test-report.md`" in generated_testing and "测试报告" in generated_testing, "生成项目的测试策略未说明版本测试报告口径")
    notes = text(work / "frontend/src/config/releaseNotes.ts")
    c.require(f"version: '{project_version}'" in notes and "date: '2030-01-02'" in notes, "releaseNotes 版本或发布日期不正确")
    c.require("杏子初始化版本：面向社区运营团队的活动筹备与协作后台" in notes and "原创" not in notes.split("export const releaseNotes", 1)[-1], "releaseNotes 未使用项目定位或仍冒称原创品牌")
    c.require("操作指南" in notes and "默认不再弹出初始密码修改提示" in notes, "生成的用户更新说明未反映保留的操作指南或默认不改密提示")
    notes_body = notes.split("export const releaseNotes", 1)[-1]
    c.require(notes_body.count("version: '") == 1, "系统更新日志未清理为仅保留新项目初始化条目")
    c.require(all(token not in notes_body for token in ("慕斯", "Mousse", "mousse", "香草奶油", "抹茶", "莓果", "海盐", "原味", "Task2")), "系统更新日志仍残留模板品牌、历史或旧皮肤名称")
    pkg = json.loads(text(work / "frontend/package.json"))
    c.require(pkg.get("description") == "杏子 · 面向社区运营团队的活动筹备与协作后台", "package.json description 未按定位更新")
    for rel, marker in ((".github/PULL_REQUEST_TEMPLATE.md", "杏子（Apricot）"), (".github/ISSUE_TEMPLATE/bug_report.yml", "杏子可复现的问题"), (".github/ISSUE_TEMPLATE/feature_request.yml", "为杏子提交")):
        c.require(marker in text(work / rel), f"{rel} 未生成项目专属模板")
    c.require(all("<!-- init:" not in text(work / rel) and "<!-- /init:" not in text(work / rel) for rel in SHARED_DOCS), "收尾后共享文档仍残留初始化区块标记")

    # 界面文案：登录为居中单卡且无项目介绍；首页保留欢迎块与快捷入口并随品牌改名。
    login = text(work / "frontend/src/views/login.vue")
    c.require('class="login-form"' in login and "login-brand" not in login, "登录页未保持居中单卡或无介绍文字")
    c.require(all(token not in login for token in ("后台管理模板", "模板特性", "轻盈的界面之下", "分层清晰的后台管理模板")), "登录页仍残留模板说明文案")
    index = text(work / "frontend/src/views/index.vue")
    c.require("home-welcome" in index and "欢迎使用杏子" in index and "快捷入口配置" in index, "首页欢迎块或快捷入口未随项目保留")
    c.require(all(token not in index for token in ("慕斯", "模板特性", "后台管理模板")), "首页仍残留模板品牌或模板特性文案")
    c.require((work / "frontend/src/utils/shortcut.ts").is_file(), "首页保留时快捷入口工具不应被清理")

    # 设计骨架与示例参考分离、版本过程文档重置。
    skeleton = text(work / "doc/system-design/01-data-dictionary.csv").splitlines()
    matrix = text(work / "doc/system-design/04-permission-matrix.csv").splitlines()
    c.require(len(skeleton) == 1 and skeleton[0].startswith("对象,字段,") , "数据字典未生成仅有表头的待办骨架")
    c.require(len(matrix) == 1 and "admin（超级管理员）" in matrix[0] and "common" not in matrix[0] and "普通角色" not in matrix[0], "权限矩阵未生成仅含 admin/业务角色的待办表头，或仍残留普通角色")
    c.require("待团队" in text(work / "doc/system-design/README.md") and "demo-ticket" in text(work / "doc/system-design/README.md"), "系统设计说明未标明待办状态与参考目录")
    c.require("待办骨架" in text(work / "doc/system-design/02-page-design.md") and "待办骨架" in text(work / "doc/system-design/03-business-flow.md"), "页面或流程设计未生成待办骨架")
    for name in ("01-data-dictionary.csv", "02-page-design.md", "03-business-flow.md", "04-permission-matrix.csv"):
        c.require((work / "doc/examples/demo-ticket" / name).is_file(), f"示例参考缺少原设计文件：{name}")
    c.require("demo:ticket:complete" in text(work / "doc/examples/demo-ticket/04-permission-matrix.csv"), "示例参考矩阵内容未完整归档")
    c.require("示例工单参考" in text(work / "doc/examples/demo-ticket/README.md"), "示例参考目录缺少用途说明")
    impl_path = work / f"doc/v{project_version}-implementation-guide.md"
    c.require("面向社区运营团队的活动筹备与协作后台" in text(impl_path) and "待用户确认" in text(impl_path), "实现指南未重置为项目初始化骨架与待确认状态")
    c.require("已有可用服务器" in text(impl_path) and "当前尚未执行真实部署" in text(impl_path), "实现指南未记录部署访谈状态或未澄清尚未真实部署")
    report = text(work / f"doc/v{project_version}-test-report.md")
    c.require("待实测" in report and "不得预填通过" in report and "待用户确认" in report, "测试报告未重置为待实测骨架")
    c.require("已有可用服务器" in report and "当前尚未执行真实部署" in report, "测试报告未记录部署访谈状态或误称已部署")
    changelog = text(work / "CHANGELOG.md")
    c.require("慕斯（Mousse）" in changelog and "完成初始化收尾" in changelog and f"模板 `v{template_version}`" in changelog and f"起始版本为 `v{project_version}`" in changelog, "CHANGELOG 缺少模板溯源、项目起始版本或收尾条目")
    c.require(not (work / f"doc/v{template_version}-implementation-guide.md").exists() or template_version == project_version, "实现指南仍沿用模板版本号命名")
    c.require(not (work / f"doc/v{template_version}-test-report.md").exists() or template_version == project_version, "测试报告仍沿用模板版本号命名")

    residues = scan_final_residue(work)
    for hit in residues:
        c.require(False, hit)
    c.require(not residues, "收尾后仍存在模板品牌或机制残留")
    for hook in ("check_version_annotations.py", "check_doc_tables.py", "test_check_version_annotations.py"):
        p = run_python(work / ".agents/hooks" / hook, str(work)) if hook != "test_check_version_annotations.py" else run_python(work / ".agents/hooks" / hook)
        c.require(p.returncode == 0, f"收尾后钩子 {hook} 失败：{p.stdout.strip()} {p.stderr.strip()}")
    for contract in ("version_contract.py", "sql_contract.py", "permission_contract.py", "frontend_contract.py"):
        p = run_python(work / "e2e" / contract)
        c.require(p.returncode == 0, f"收尾后静态契约 {contract} 失败：{p.stdout.strip()} {p.stderr.strip()}")
    again = subprocess.run([sys.executable, "-B", str(repeat_finalizer), "--root", str(work), "--summary", "重复收尾应被拒绝", "--apply"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    c.require(again.returncode == 1 and "收尾失败" in again.stderr and not (work / ".agents/skills/project-init").exists(), "收尾器应拒绝重复收尾且不再生成模板入口")


def smoke_build(work: Path, c: Checker) -> None:
    """对收尾后的独立临时项目执行真实构建链，确认生成物可继续开发而不是只通过文本检查。"""
    print("构建冒烟：对收尾后的临时项目执行 Maven 与前端完整构建，耗时较长……", flush=True)

    def run_step(label: str, args: list[str], cwd: Path, timeout: int) -> bool:
        exe = shutil.which(args[0])
        if not exe:
            c.require(False, f"构建冒烟缺少可执行命令：{args[0]}（{label}）")
            return False
        print(f"  [{label}] {' '.join(args)}", flush=True)
        try:
            proc = subprocess.run(
                [exe, *args[1:]], cwd=str(cwd), capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            c.require(False, f"生成项目构建失败：{label}（{type(exc).__name__}: {exc}）")
            return False
        if proc.returncode != 0:
            tail = "\n".join(((proc.stdout or "") + "\n" + (proc.stderr or "")).strip().splitlines()[-25:])
            print(tail, flush=True)
            c.require(False, f"生成项目构建失败：{label}（退出码 {proc.returncode}）")
            return False
        c.require(True, f"生成项目{label}通过")
        return True

    backend = work / "backend"
    if run_step("后端 Maven 测试并打包", ["mvn", "-B", "-ntp", "package"], backend, 1500):
        jar = backend / "ruoyi-admin" / "target" / "ruoyi-admin.jar"
        c.require(jar.is_file() and jar.stat().st_size > 1_000_000, "生成项目后端打包后缺少可运行 ruoyi-admin.jar")

    frontend = work / "frontend"
    if run_step("前端 npm ci", ["npm", "ci", "--no-audit", "--no-fund"], frontend, 900):
        run_step("前端 ESLint 棘轮", ["npm", "run", "lint"], frontend, 600)
        run_step("前端类型棘轮", ["npm", "run", "typecheck"], frontend, 900)
        if run_step("前端生产构建", ["npm", "run", "build:prod"], frontend, 900):
            c.require((frontend / "dist" / "index.html").is_file(), "生成项目前端生产构建缺少 dist/index.html")


def simulate(root: Path, version: str, c: Checker, with_build: bool = False) -> None:
    project_version = "1.4.0"  # 故意不同于模板版本，证明新项目起始版本来自访谈参数而非继承模板
    with tempfile.TemporaryDirectory(prefix="mousse-template-") as tmp:
        work = Path(tmp) / "project"
        shutil.copytree(root, work, ignore=IGNORE)
        script = work / ".agents/skills/project-init/scripts/init_project.py"
        common = [sys.executable, "-B", str(script), "--root", str(work), "--zh-name", "杏子", "--en-name", "Apricot", "--slug", "apricot", "--author", "Example Maintainer", "--year", "2030"]
        before_init = text(work / "frontend/package.json")
        spec = importlib.util.spec_from_file_location("apricot_init_project", script)
        init_module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(init_module)
        for raw, expected in (
            ("1.0.0", "1.0.0"), ("v1.0.0", "1.0.0"), ("V1.0.0", "1.0.0"), ("1.0", "1.0.0"),
            ("1", "1.0.0"), ("  v1.4  ", "1.4.0"), ("v0.1.0-beta.1", "0.1.0-beta.1"),
            ("01.02.003", "1.2.3"), ("v1.0-beta", "1.0.0-beta"),
        ):
            c.require(init_module.normalize_project_version(raw) == expected, f"常见起始版本写法未被正确规范化：{raw!r} -> {init_module.normalize_project_version(raw)!r}，期望 {expected!r}")
        for bad in ("", "abc", "1.0.0.0", "1.0.0-", "版本1", "1.0.0+"):
            c.require(init_module.normalize_project_version(bad) is None, f"无法识别为版本号的输入不应被接受：{bad!r}")
        missing = subprocess.run(common + ["--apply"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        c.require(missing.returncode == 2 and "--version" in missing.stderr, "init_project.py 未要求显式传入 --version，可能静默沿用模板版本")
        for bad in ("abc", "1.0.0.0", "版本1"):
            rejected = subprocess.run(common + ["--version", bad, "--apply"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            c.require(rejected.returncode == 1 and "无法识别起始版本号" in rejected.stderr, f"无法识别的起始版本输入未被拒绝：{bad}")
        c.require(text(work / "frontend/package.json") == before_init and (work / ".agents/skills/project-init/.init-state.json").exists() is False and (work / ".template-version").exists(), "缺少 --version 或输入无法识别时不应写入任何初始化改动")
        # 故意用带 v 前缀且省略修订号的写法走完整流程，验证规范化后的版本贯穿所有产物。
        cmd = common + ["--version", "v1.4", "--apply"]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        c.require(proc.returncode == 0, f"参考初始化执行失败：{proc.stderr.strip() or proc.stdout.strip()}")
        if proc.returncode != 0:
            return
        state = json.loads(text(work / ".agents/skills/project-init/.init-state.json"))
        c.require(state.get("schema") == 2 and state.get("template", {}).get("version") == version and state.get("project", {}).get("version") == project_version, "初始化状态未分别记录模板版本与项目起始版本")
        c.require(not (work / ".template-version").exists(), "初始化后仍保留 .template-version")
        c.require(not (work / ".template-manifest.json").exists(), "初始化后仍保留模板清单")
        c.require((work / f"backend/sql/apricot_v{project_version}.sql").exists(), f"派生项目 SQL 增量文件名未改为 apricot_v{project_version}.sql（不得沿用模板版本 {version}）")
        c.require(not (work / f"backend/sql/apricot_v{version}.sql").exists() or version == project_version, "示例 SQL 仍沿用模板版本号")
        c.require(not (work / "backend/sql/mousse_v0.1.0.sql").exists(), "旧 SQL 文件名仍存在")
        c.require((work / "deploy/target.local.env.example").is_file() and "DEPLOY_DIR=/opt/apricot" in text(work / "deploy/target.local.env.example"), "派生项目部署目标示例未随 slug 更新")
        c.require("target.local.env" in text(work / "deploy/.gitignore") and not (work / "deploy/target.local.env").exists(), "品牌阶段不应提前生成实际部署目标档案")
        c.require((work / "frontend/src/directive/apricotLoading.ts").exists(), "加载指令未随品牌改名")
        c.require((work / "frontend/src/components/ApricotEmpty/index.vue").exists(), "空态组件目录未随品牌改名")
        c.require((work / "frontend/src/assets/images/login-apricot.svg").exists(), "登录背景未随品牌改名")
        pkg = json.loads(text(work / "frontend/package.json"))
        c.require(pkg.get("name") == "apricot-ui", f"package.json name 未重命名：{pkg.get('name')}")
        c.require(pkg.get("version") == project_version, f"package.json version 未改为起始版本 {project_version}：{pkg.get('version')}")
        settings_text = text(work / "frontend/src/settings.ts")
        c.require("杏子" in settings_text and f"const version = '{project_version}'" in settings_text and "慕斯" not in settings_text, "settings.ts 的项目名称或起始版本未替换")
        lock = json.loads(text(work / "frontend/package-lock.json"))
        c.require(lock.get("version") == project_version and lock.get("packages", {}).get("", {}).get("version") == project_version, "package-lock.json 根版本未改为项目起始版本")
        notes_after_init = text(work / "frontend/src/config/releaseNotes.ts")
        c.require(f"version: '{project_version}'" in notes_after_init, "初始化后当前用户更新说明版本未改为项目起始版本，四源不一致")
        parent_pom = text(work / "backend/pom.xml")
        c.require(f"<artifactId>ruoyi</artifactId>\n    <version>{project_version}</version>" in parent_pom and f"<ruoyi.version>{project_version}</ruoyi.version>" in parent_pom, "Maven 父工程版本或 ruoyi.version 未改为项目起始版本")
        child_poms = sorted((work / "backend").glob("*/pom.xml"))
        c.require(len(child_poms) >= 6 and all(f"<groupId>com.ruoyi</groupId>\n        <version>{project_version}</version>" in text(child) for child in child_poms), "Maven 子模块父版本未全部改为项目起始版本")
        compose_after_init = text(work / "deploy/docker-compose.yml")
        c.require(f"image: apricot-backend:{project_version}" in compose_after_init and f"image: apricot-frontend:{project_version}" in compose_after_init, "Compose 镜像标签未改为项目起始版本")
        c.require(f"version: {project_version}" in text(work / "backend/ruoyi-admin/src/main/resources/application.yml") and f"version: {project_version}" in text(work / "deploy/config/application.yml"), "运行配置版本未改为项目起始版本")
        c.require((work / "frontend/src/views/guide/demo.ts").is_file() and "demoGuideChapters" in text(work / "frontend/src/views/guide/content.ts"), "品牌初始化后操作指南与模板示例章节应完整保留，等待收尾决定")
        c.require("APRICOT_LOADING_SVG" in text(work / "frontend/src/config/loading.ts"), "加载器常量未替换")
        c.require("Copyright (c) 2030 Example Maintainer" in text(work / "LICENSE"), "LICENSE 版权人/年份未替换")
        changelog = text(work / "CHANGELOG.md")
        c.require("## [未发布]" in changelog and f"后台管理模板 `v{version}`" in changelog and f"起始版本为 `v{project_version}`" in changelog, "新项目 CHANGELOG 未按中文初始条目重置或未分别记录模板版本与项目起始版本")
        c.require("慕斯（Mousse）" in changelog, "新项目 CHANGELOG 缺少模板溯源")
        for hit in scan_old_brand(work, ["慕斯", "Mousse", "MOUSSE", "mousse", "SpeakingBottle"]):
            c.require(False, hit)
        for hook in ("check_version_annotations.py", "check_doc_tables.py"):
            p = subprocess.run([sys.executable, "-B", str(work / ".agents/hooks" / hook), str(work)], capture_output=True, text=True, encoding="utf-8", errors="replace")
            c.require(p.returncode == 0, f"初始化后 {hook} 失败：{p.stdout.strip()} {p.stderr.strip()}")
        again = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        c.require(again.returncode == 1, "初始化器应拒绝覆盖已初始化项目")
        # 向待收尾副本的基线注入示例用户/角色/部门/授权，验证 finalize 会真正清理而非仅依赖模板原本干净。
        baseline_path = work / "backend/sql/ry_20260417.sql"
        baseline_path.write_text(text(baseline_path) + "\ninsert into sys_dept values(101, 100, '0,0,101', '示例部门', 0, '', '', '', '0', '0', 'B0001', sysdate(), '', null);\ninsert into sys_user values(100, 100, 'B0002', '张三', '00', '', '', '2', '', '', '0', '0', '', null, null, 'B0001', sysdate(), '', null, '示例人员');\ninsert into sys_role values('100', '示例主管', 'demo_manager', 3, 1, 1, 1, '0', '0', 'B0001', sysdate(), '', null, '示例角色');\ninsert into sys_user_role values ('100', '100');\ninsert into sys_role_menu values ('100', '2000');\n", encoding="utf-8")
        simulate_finalize(work, version, project_version, c)
        if with_build:
            if c.failures:
                print("前置自测已有失败，跳过构建冒烟。", flush=True)
            else:
                smoke_build(work, c)


def main(argv: list[str]) -> int:
    args = argv[1:]
    with_build = "--with-build" in args
    positional = [item for item in args if item != "--with-build"]
    root = Path(positional[0] if positional else ".").resolve()
    if not (root / ".agents").is_dir():
        print("目录不是慕斯仓库：缺少 .agents", file=sys.stderr)
        return 1
    if not (root / ".template-version").exists() and not (root / ".template-manifest.json").exists():
        print("已初始化项目（无 .template-version / 模板清单），跳过模板自测。")
        return 0
    checker = Checker()
    version = check_source(root, checker)
    if not checker.failures:
        simulate(root, version, checker, with_build)
    return checker.report()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
