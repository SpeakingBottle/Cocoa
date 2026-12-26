#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""慕斯后台领域模板 —— 初始化收尾器（第二阶段）。

在 init_project.py --apply 之后运行，把“换过名字的模板”收尾为可独立演进的真实项目：

1. 读取 project-init/.init-state.json 中的项目身份，校验产品元数据一致；
2. 生成项目专属的 README、AGENTS、用户更新说明、Issue/PR 模板、
   初始化阶段的实现指南与测试报告，以及 doc/system-design 待办骨架；
3. 将示例工单的原始设计移到 doc/examples/demo-ticket/ 作为参考，而不是冒充正式设计；
4. 保留品牌阶段替换后的首页（欢迎块与快捷入口）并复核挂载点，按新项目身份改写 package description；
5. 清理 system-develop 中只属于模板维护的说明、模板自测与旧入口引用；
6. 移除一次性初始化技能、模板自测钩子、模板清单 CI 任务、模板状态与版本文件，更新 CI；
7. 在写入前做残留扫描：除 CHANGELOG 的初始化溯源外，生成后的仓库不得再出现模板品牌或
   模板机制名称；任何锚点不匹配都会在写入前失败，不留下半收尾状态。

品牌图形（Logo、背景、加载/空态图形）仍需项目提供原创资产，本脚本只生成文档待办，不伪造设计。

用法：
  python .agents/skills/project-init/scripts/finalize_project.py --root . \
    --summary "面向社区运营团队的活动筹备与协作后台" \
    --tagline "让每一次活动，都有清晰的流程与记录" \
    --release-date 2026-12-25 --apply

不加 --apply 只做完整预检与变更摘要。退出码：0 成功；1 前置/参数/锚点/残留错误；2 用法错误。
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR.parent / "assets"
STATE_REL = ".agents/skills/project-init/.init-state.json"
SKIP_DIRS = {".git", "node_modules", "target", "dist", ".idea", ".vscode", "__pycache__", ".pytest_cache", ".playwright-mcp"}
TEXT_EXTS = {
    ".md", ".csv", ".txt", ".py", ".java", ".xml", ".yml", ".yaml", ".properties", ".sql", ".json",
    ".ts", ".tsx", ".js", ".jsx", ".cjs", ".vue", ".scss", ".css", ".html", ".svg", ".sh", ".ps1",
    ".example", ".conf", ".cnf", ".dockerignore", ".editorconfig", ".gitattributes", ".gitignore", ".gitkeep",
}
TEXT_NAMES = {"Dockerfile", "LICENSE", ".env.example", ".env.development", ".env.production", ".env.staging", ".dockerignore", ".gitignore", ".editorconfig", ".gitattributes"}
SD_FILES = ["01-data-dictionary.csv", "02-page-design.md", "03-business-flow.md", "04-permission-matrix.csv"]
ISSUE_DIR = ".github/ISSUE_TEMPLATE"
GENERATED_ASSETS = {
    "README.md": "README.md.tmpl",
    "AGENTS.md": "AGENTS.md.tmpl",
    "frontend/src/config/releaseNotes.ts": "releaseNotes.ts.tmpl",
    ".github/PULL_REQUEST_TEMPLATE.md": "PULL_REQUEST_TEMPLATE.md.tmpl",
    f"{ISSUE_DIR}/bug_report.yml": "bug_report.yml.tmpl",
    f"{ISSUE_DIR}/feature_request.yml": "feature_request.yml.tmpl",
    "e2e/README.md": "e2e_README.md.tmpl",
    "doc/system-design/README.md": "system-design_README.md.tmpl",
    "doc/system-design/02-page-design.md": "system-design_02-page-design.md.tmpl",
    "doc/system-design/03-business-flow.md": "system-design_03-business-flow.md.tmpl",
    "doc/examples/demo-ticket/README.md": "examples_demo-ticket_README.md.tmpl",
}
BRAND_TOKENS = ["慕斯", "Mousse", "MOUSSE", "mousse", "SpeakingBottle"]
# 收尾后仍出现即说明有模板机制残留；CHANGELOG 的初始化溯源与业务术语不在此列。
STALE_PATTERNS = [
    r"project-init", r"check_template", r"template-selftest", r"\.template-(?:version|manifest)",
    r"init_project\.py", r"finalize_project\.py", r"模板源", r"模板自身", r"模板默认", r"模板增量",
    r"模板自测", r"模板初始化", r"模板专属", r"本模板", r"模板仓库", r"模板贡献", r"模板使用",
    r"模板只", r"模板会", r"模板专用", r"初始化自测", r"初始化器", r"派生项目", r"派生新",
]


class FinalizeError(Exception):
    """前置、锚点或残留校验失败；在写入前抛出。"""


@dataclass
class Plan:
    writes: dict[str, str] = field(default_factory=dict)
    moves: list[tuple[str, str]] = field(default_factory=list)
    deletes: list[str] = field(default_factory=list)
    delete_dirs: list[str] = field(default_factory=list)


def use_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except (AttributeError, OSError, ValueError):
            pass


def fail(message: str) -> int:
    print(f"收尾失败：{message}", file=sys.stderr)
    return 1


def read(root: Path, rel: str) -> str:
    path = root / rel
    if not path.is_file():
        raise FinalizeError(f"缺少收尾所需文件：{rel}")
    return path.read_text(encoding="utf-8-sig")


def replace_once(text: str, old: str, new: str, rel: str) -> str:
    hits = text.count(old)
    if hits != 1:
        raise FinalizeError(f"{rel}: 期望锚点恰好出现 1 次，实际 {hits} 次：{old[:70]!r}")
    return text.replace(old, new, 1)


def replace_pattern(text: str, pattern: str, new: str, rel: str, flags: int = 0) -> str:
    updated, hits = re.subn(pattern, lambda _match: new, text, count=1, flags=flags)
    if hits != 1:
        raise FinalizeError(f"{rel}: 期望模式恰好命中 1 次，实际 {hits} 次：{pattern[:70]!r}")
    return updated


def render(template: str, context: dict[str, str], label: str) -> str:
    result = template
    for key, value in context.items():
        result = result.replace("{{" + key + "}}", value)
    leftover = re.search(r"\{\{[A-Z0-9_]+\}\}", result)
    if leftover:
        raise FinalizeError(f"{label}: 模板占位符未提供：{leftover.group(0)}")
    return result


def asset(name: str, context: dict[str, str]) -> str:
    path = ASSETS_DIR / name
    if not path.is_file():
        raise FinalizeError(f"初始化工具缺少模板资产：{name}")
    return render(path.read_text(encoding="utf-8"), context, name)


def ts_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace("'", "\\'")


def load_identity(root: Path, summary: str, tagline: str, release_date: str) -> dict[str, str]:
    if not (root / STATE_REL).is_file():
        raise FinalizeError("当前目录不是待收尾的初始化项目（缺少 project-init/.init-state.json）。请先运行 init_project.py --apply；已完成收尾的项目无需重复运行。")
    if (root / ".template-version").exists() or (root / ".template-manifest.json").exists():
        raise FinalizeError("仓库仍处于模板源状态，不能直接收尾；请在独立副本中先运行 init_project.py --apply。")
    try:
        state = json.loads(read(root, STATE_REL))
    except json.JSONDecodeError as exc:
        raise FinalizeError(f"初始化状态不是有效 JSON：{exc}") from exc
    template = state.get("template") if isinstance(state, dict) else None
    project = state.get("project") if isinstance(state, dict) else None
    if state.get("schema") != 1 or not isinstance(template, dict) or not isinstance(project, dict):
        raise FinalizeError("初始化状态版本或结构不受支持，请使用与 init_project.py 配套的 finalize_project.py。")
    if template.get("name") != "Mousse" or not re.fullmatch(r"\d+\.\d+\.\d+", str(template.get("version", ""))):
        raise FinalizeError("初始化状态中的模板身份无效。")
    version = str(template["version"])
    zh = str(project.get("zhName", "")).strip()
    en = str(project.get("enName", ""))
    slug = str(project.get("slug", ""))
    author = str(project.get("author", "")).strip()
    year = project.get("year")
    if not zh or not re.fullmatch(r"[A-Z][A-Za-z0-9]*", en) or not re.fullmatch(r"[a-z][a-z0-9-]*", slug) or not author or not isinstance(year, int) or not 2000 <= year <= 2100:
        raise FinalizeError("初始化状态中的项目名称、标识、版权人或年份无效。")
    summary = summary.strip().rstrip("。.!！;；")
    tagline = (tagline if tagline is not None else summary).strip().rstrip("。.!！;；")
    if not 2 <= len(summary) <= 160 or not 2 <= len(tagline) <= 160:
        raise FinalizeError("--summary 与 --tagline 去除首尾空白后应为 2–160 个字符。")
    if any(ch in summary + tagline for ch in "<>&\r\n\t") or "{{" in summary + tagline or "}}" in summary + tagline:
        raise FinalizeError("--summary / --tagline 不能包含 < > &、控制字符或模板占位符。")
    try:
        date.fromisoformat(release_date)
    except ValueError as exc:
        raise FinalizeError("--release-date 应为有效的 YYYY-MM-DD 日期。") from exc
    # 防止在错误目录或仅完成品牌替换的损坏副本上收尾。
    try:
        pkg = json.loads(read(root, "frontend/package.json"))
        settings = read(root, "frontend/src/settings.ts")
        license_text = read(root, "LICENSE")
    except json.JSONDecodeError as exc:
        raise FinalizeError("frontend/package.json 无法解析。") from exc
    if pkg.get("name") != f"{slug}-ui" or pkg.get("version") != version:
        raise FinalizeError("package.json 的名称或版本与初始化状态不一致，拒绝继续。")
    if f"const version = '{version}'" not in settings or zh not in settings:
        raise FinalizeError("settings.ts 的版本或项目名称与初始化状态不一致，拒绝继续。")
    if f"Copyright (c) {year} {author}" not in license_text:
        raise FinalizeError("LICENSE 的版权人与年份与初始化状态不一致，拒绝继续。")
    sql_file = f"{slug}_v{version}.sql"
    if not (root / "backend/sql" / sql_file).is_file():
        raise FinalizeError(f"缺少按初始化状态命名的示例增量 SQL：backend/sql/{sql_file}")
    env_prefix = re.sub(r"[^A-Za-z0-9]", "", en).upper()
    core = {
        "ZH_NAME": zh, "EN_NAME": en, "SLUG": slug, "AUTHOR": author, "YEAR": str(year), "VERSION": version,
        "SUMMARY": summary, "TAGLINE": tagline, "RELEASE_DATE": release_date,
        "SUMMARY_TS": ts_escape(summary), "ZH_NAME_TS": ts_escape(zh), "SQL_FILE": sql_file,
        "LOGIN_SVG": f"login-{slug}.svg", "ENV_PREFIX": env_prefix,
    }
    # 供 Vue 模板文本直接使用；已拒绝 HTML 特殊字符，再做转义以防属性/文本上下文遗漏。
    core["ZH_NAME_HTML"] = html.escape(zh, quote=True)
    core["SUMMARY_HTML"] = html.escape(summary, quote=True)
    core["TAGLINE_HTML"] = html.escape(tagline, quote=True)
    return core


def rewrite_home(root: Path, ctx: dict[str, str], plan: Plan) -> None:
    """首页随项目保留：品牌名已由品牌阶段替换，这里只复核关键挂载点并同步欢迎标题。"""
    rel = "frontend/src/views/index.vue"
    src = read(root, rel)
    src = replace_once(src, f'<h1 id="home-title" class="home-welcome__title">欢迎使用{ctx["ZH_NAME"]}</h1>', f'<h1 id="home-title" class="home-welcome__title">欢迎使用{ctx["ZH_NAME"]}</h1>', rel)
    for marker in ('home-welcome', 'home-shortcut', '快捷入口配置', 'Changelog'):
        if marker not in src:
            raise FinalizeError(f"{rel}: 首页缺少预期挂载点 {marker}，锚点可能已变化。")
    if "模板特性" in src or "后台管理模板" in src:
        raise FinalizeError(f"{rel}: 首页仍残留模板自述文案。")
    plan.writes[rel] = src


def cleanup_guide(root: Path, plan: Plan) -> None:
    """清理操作指南：删除独立指南页面、顶栏入口与静态路由。"""
    rel = "frontend/src/layout/components/Navbar.vue"
    src = read(root, rel)
    block = """      <!-- 操作指南：新标签页打开独立整页 /guide（不套 Layout），不打断当前页面 -->
      <el-tooltip content="操作指南" effect="dark" placement="bottom">
        <div class="right-menu-item hover-effect guide-entry" @click="openGuide">
          <el-icon><Memo /></el-icon>
        </div>
      </el-tooltip>

"""
    src = replace_once(src, block, "", rel)
    fn = """/** 操作指南：按路由解析出带 base 的地址后新开标签页；被浏览器拦截时退回当前页跳转。 */
function openGuide(): void {
  const { href } = router.resolve({ path: '/guide' })
  const opened = window.open(href, '_blank')
  if (!opened) router.push('/guide')
}

"""
    src = replace_once(src, fn, "", rel)
    css = """

      /* 操作指南入口：与左右图标同一行高与颜色，图标垂直居中 */
      &.guide-entry {
        display: flex;
        align-items: center;
        font-size: var(--ms-icon-md);
      }"""
    src = replace_once(src, css, "", rel)
    if "guide" in src.lower():
        raise FinalizeError(f"{rel}: 操作指南入口未清理干净，锚点可能已变化。")
    plan.writes[rel] = src

    rel = "frontend/src/router/index.ts"
    src = read(root, rel)
    lines = src.split("\n")
    path_idx = [i for i, line in enumerate(lines) if "path: '/guide'" in line]
    if len(path_idx) != 1:
        raise FinalizeError(f"{rel}: 未找到唯一的操作指南静态路由。")
    idx = path_idx[0]
    start = next(i for i in range(idx, -1, -1) if lines[i].rstrip() == "  {")
    end = next(i for i in range(idx, len(lines)) if lines[i].rstrip() in {"  },", "  }"})
    del lines[start : end + 1]
    updated = "\n".join(lines)
    if "/guide" in updated or "Guide" in updated:
        raise FinalizeError(f"{rel}: 操作指南路由未清理干净。")
    # 删除后若留下连续空行只保留一个
    updated = updated.replace("\n\n\n", "\n\n")
    plan.writes[rel] = updated


def cleanup_demo(root: Path, ctx: dict[str, str], plan: Plan) -> None:
    """清理示例模块：后端模块、前端页面/接口/类型、增量 SQL、本地场景与构建登记。"""
    rel = "backend/pom.xml"
    src = read(root, rel)
    updated, hits = re.subn(r"(?m)^\s*<module>ruoyi-demo</module>\n", "", src)
    if hits != 1:
        raise FinalizeError(f"{rel}: 未找到唯一的 ruoyi-demo 模块登记。")
    # 同时移除 dependencyManagement 中的示例模块条目（含上方注释），避免残留失效坐标。
    updated, hits = re.subn(
        r"\n\s*<!-- 示例业务模块[^\n]*-->\n\s*<dependency>\n\s*<groupId>com\.ruoyi</groupId>\n\s*<artifactId>ruoyi-demo</artifactId>\n\s*<version>\$\{ruoyi\.version\}</version>\n\s*</dependency>\n",
        "\n",
        updated,
    )
    if hits != 1:
        raise FinalizeError(f"{rel}: 未找到唯一的 ruoyi-demo 依赖管理条目。")
    plan.writes[rel] = updated

    # 启动模块曾直接声明对示例模块的依赖；只删父 POM 的 dependencyManagement 会让生成项目的 Maven 直接报缺少版本。
    rel = "backend/ruoyi-admin/pom.xml"
    src = read(root, rel)
    updated, hits = re.subn(
        r"\n\s*<!-- 示例模块[^\n]*-->\n\s*<dependency>\n\s*<groupId>com\.ruoyi</groupId>\n\s*<artifactId>ruoyi-demo</artifactId>\n\s*</dependency>\n",
        "\n",
        src,
    )
    if hits != 1:
        raise FinalizeError(f"{rel}: 未找到唯一的 ruoyi-demo 启动模块依赖。")
    plan.writes[rel] = updated

    rel = "frontend/src/types/api/index.ts"
    src = read(root, rel)
    block = "// 示例工单模块\nexport * from \"./demo/ticket\";\n"
    src = replace_once(src, block, "", rel)
    plan.writes[rel] = src

    rel = "deploy/backend/Dockerfile"
    src = read(root, rel)
    src = replace_once(src, "COPY backend/ruoyi-demo/pom.xml ./ruoyi-demo/pom.xml\n", "", rel)
    plan.writes[rel] = src

    rel = "deploy/docker-compose.yml"
    src = read(root, rel)
    lines = [line for line in src.split("\n") if "/docker-entrypoint-initdb.d/03-" not in line]
    if len(lines) != len(src.split("\n")) - 1:
        raise FinalizeError(f"{rel}: 未找到唯一的示例模块 SQL 挂载行。")
    updated = "\n".join(lines)
    updated = replace_once(updated, "三份脚本（原生基线 → Quartz → 示例模块）", "两份脚本（原生基线 → Quartz）", rel)
    plan.writes[rel] = updated

    rel = "e2e/run.py"
    src = read(root, rel)
    src = replace_pattern(src, r"LOCAL_SUITE = \[\n.*?\n\]\n", "LOCAL_SUITE = []  # 新项目在此登记真实服务场景；示例模块已随初始化清理\n", rel, re.S)
    plan.writes[rel] = src

    plan.delete_dirs.extend([
        "backend/ruoyi-demo",
        "frontend/src/views/demo",
        "frontend/src/api/demo",
        "frontend/src/types/api/demo",
        "frontend/src/views/guide",
    ])
    plan.deletes.extend([
        incremental_sql_rel(ctx),
        "e2e/demo_ticket_lifecycle.py",
        "e2e/native_baseline_lifecycle.py",
    ])
    # 清理后不得残留示例模块引用
    refs = {
        "backend/pom.xml": "ruoyi-demo",
        "backend/ruoyi-admin/pom.xml": "ruoyi-demo",
        "frontend/src/types/api/index.ts": "demo/ticket",
        "deploy/backend/Dockerfile": "ruoyi-demo",
        "deploy/docker-compose.yml": "/initdb.d/03-",
        "e2e/run.py": "demo_ticket_lifecycle",
    }
    for rel, token in refs.items():
        if token in plan.writes[rel]:
            raise FinalizeError(f"{rel}: 清理后仍含示例模块引用 {token!r}。")



BASELINE_SEED_TABLES = ("sys_dept", "sys_user", "sys_role", "sys_user_role", "sys_role_menu")


def sanitize_baseline_sql(source: str) -> tuple[str, list[str]]:
    """清除生成项目基线中除超级管理员以外的示例用户/角色/部门及其绑定，并把默认工号序列归位到 B0002。

    生成项目的运行库只需原生管理员与根部门；示例模块及其人员 SQL 已被清理。本函数仍在写入前过滤
    基线种子，防止上游更新或后续误改把示例人员/角色/部门带回初始化产物。只处理单行 INSERT 种子。
    """
    kept: list[str] = []
    removed: list[str] = []
    for line in source.splitlines(keepends=True):
        match = re.match(r"(?i)^insert into (sys_dept|sys_user|sys_role|sys_user_role|sys_role_menu) values\s*\(\s*'?([^,'\s]+)", line)
        if not match:
            kept.append(line)
            continue
        table, first = match.group(1).lower(), match.group(2)
        if table == "sys_dept":
            keep = first == "100"
        elif table == "sys_user":
            keep = first == "1"
        elif table == "sys_role":
            keep = first == "1"
        elif table == "sys_user_role":
            keep = re.match(r"(?i)^insert into sys_user_role values\s*\(\s*'1'\s*,\s*'1'\s*\)", line) is not None
        else:
            keep = first == "1"
        if keep:
            kept.append(line)
        else:
            removed.append(f"{table}:{first}")
    updated = "".join(kept).rstrip() + "\n"
    updated, hits = re.subn(r"(?m)^(insert into sys_employee_sequence values \('employee_id', )\d+(, sysdate\(\)\);)$", r"\g<1>2\g<2>", updated)
    if hits != 1:
        raise FinalizeError("基线工号序列种子缺失或格式变化，无法归位到下一个 B0002。")
    def single(pattern: str, label: str) -> None:
        if len(re.findall(pattern, updated, re.M)) != 1:
            raise FinalizeError(f"收尾后的基线必须恰好保留一个{label}。")
    single(r"^insert into sys_dept values\s*\(\s*100,", "根部门")
    single(r"^insert into sys_user values\s*\(\s*1,\s*100,\s*'B0001',", "超级管理员 B0001")
    single(r"^insert into sys_role values\s*\(\s*'1',[^\n]*'admin'", "超级管理员角色")
    single(r"^insert into sys_user_role values\s*\(\s*'1'\s*,\s*'1'\s*\)", "管理员角色绑定")
    return updated, removed


def sanitize_baseline_seed(root: Path, ctx: dict[str, str], plan: Plan) -> None:
    rel = "backend/sql/ry_20260417.sql"
    updated, _ = sanitize_baseline_sql(read(root, rel))
    plan.writes[rel] = updated

def incremental_sql_rel(ctx: dict[str, str]) -> str:
    return f"backend/sql/{ctx['SQL_FILE']}"


def generated_docs(ctx: dict[str, str]) -> dict[str, str]:
    return {rel: asset(name, ctx) for rel, name in GENERATED_ASSETS.items()}


def rewrite_package(root: Path, ctx: dict[str, str], plan: Plan) -> None:
    rel = "frontend/package.json"
    try:
        pkg = json.loads(read(root, rel))
    except json.JSONDecodeError as exc:
        raise FinalizeError(f"{rel} 无法解析：{exc}") from exc
    pkg["description"] = f'{ctx["ZH_NAME"]} · {ctx["SUMMARY"]}'
    plan.writes[rel] = json.dumps(pkg, ensure_ascii=False, indent=2) + "\n"


def skeleton_docs(ctx: dict[str, str]) -> dict[str, str]:
    version = ctx["VERSION"]
    return {
        "doc/system-design/01-data-dictionary.csv": "对象,字段,中文名,类型,长度/约束,必填,默认值,说明\n",
        "doc/system-design/04-permission-matrix.csv": "资源/页面,操作,权限标识,admin（超级管理员）,业务角色,数据范围,说明\n",
        "doc/v" + version + "-implementation-guide.md": asset("implementation-guide.md.tmpl", ctx),
        "doc/v" + version + "-test-report.md": asset("test-report.md.tmpl", ctx),
    }


def tx_project_development(text: str, ctx: dict[str, str], rel: str) -> str:
    zh, en = ctx["ZH_NAME"], ctx["EN_NAME"]
    text = replace_once(text, f"模板机制、{zh}真实技术口径", f"工程资产、{zh}的技术口径", rel)
    text = replace_once(text, "主题、模板初始化时按需", "主题、模块扩展时按需", rel)
    text = replace_once(text, "- [一、模板双重身份](#一模板双重身份)", "- [一、项目基座与工程资产](#一项目基座与工程资产)", rel)
    section_one = f"""## 一、项目基座与工程资产

{zh}（{en}）当前处于初始化阶段：后台基座与示例工单可直接运行，同时保留可持续的工程治理。正式业务模块应经 `system-design` 设计后新增，不把示例工单当作完整产品范围。

- **技术基座**：Vue 3 + TypeScript 前端与 Spring Boot 4 多模块后端，若依原生通用能力继续作为系统管理底座；初始化已完成品牌、版权、数据库名与部署名的统一替换。
- **视觉资产**：五套皮肤、亮暗背景、品牌标识与加载/空态图形当前为初始化阶段的基础视觉，正式对外发布前须替换为项目自己的原创品牌设计并在回归清单中确认。
- **历史参考与交付面**：示例模块（`ruoyi-demo` 前后端、示例增量 SQL、本地场景）与操作指南已在初始化收尾时清理，`doc/examples/demo-ticket/` 仅保留四份历史设计归档供分层参考；首页保留精简欢迎块与可配置快捷入口。
- **内部技术命名**：`--ms-` 令牌、`ms-` 类前缀、`com.ruoyi` 基础包、Maven 子模块名 `ruoyi-*` 属于技术标识，无需随品牌变化，用户可见文案以当前项目品牌为准。"""
    text = replace_pattern(text, r"## 一、模板双重身份\n.*?(?=\n## 二、后端机制)", section_one, rel, re.S)
    section_five = """## 五、工程治理资产地图

| 资产 | 责任 |
|---|---|
| `AGENTS.md` | 入口：定位、文档体系、交互协议、工作流、人工复核、DoD、红线 |
| `.agents/skills/system-design` | 当前项目需求设计四件套与实现指南 |
| `.agents/skills/local-dev-runbook` | 本地 MySQL/Redis/后端/前端/Compose 启停、验证与排障 |
| `.agents/skills/leader-code-review` | 用户明确触发的一次性评审清单，用完删除 |
| `.agents/hooks/` | 版本标注、CSV 一致性与钩子自测；纳入 CI `repo-gate` |
| `e2e/run.py` + 契约脚本 | `static` 纯源码秒级检查；`local` 真实服务场景；`--list` 可查看清单 |
| `.github/workflows/ci.yml` | 后端测试/打包/覆盖率汇总，仓库门禁，前端 lint/typecheck/build，发布标签校验，卫生检查 |
| `doc/system-design/*` | 本项目系统设计真源；初始化阶段为待办骨架，参考示例见 `doc/examples/demo-ticket/` |
| `doc/system-develop/*` | 本指南、测试策略、回归清单、技术债、本地重建、部署、上线检查 |
| `doc/history-version/*` | 已归档版本的指南与报告；进行中版本放 `doc/` 根 |
| `README.md` / `CHANGELOG.md` | 项目说明、中文工程日志 |

重复出现的人为疏漏优先升级为静态契约或钩子；技术债台账记录存量类型/lint 债、真库自动化与容器/浏览器验收边界，门禁基线只许收紧。"""
    return replace_pattern(text, r"\n## 五、工程治理资产地图\n.*\Z", "\n" + section_five + "\n", rel, re.S)


def tx_testing_strategy(text: str, ctx: dict[str, str], rel: str) -> str:
    text = replace_once(text, "版本四源、模板状态、SQL 幂等", "版本四源、SQL 幂等", rel)
    new_bullet = "- 契约脚本按当前仓库实际文件与约定命名定位（SQL 增量、加载指令、空态组件、登录背景），不写死某一品牌目录；示例模块权限契约优先读 `doc/system-design/04-permission-matrix.csv`，待办骨架尚无示例权限时回退核对 `doc/examples/demo-ticket/04-permission-matrix.csv` 中的参考矩阵。业务模块替换或移除示例后，应同步更新相应契约与本文档。"
    text = replace_pattern(text, r"- 模板初始化后由 `init_project\.py`[^\n]*\n- `check_template\.py`[^\n]*\n", new_bullet + "\n", rel)
    text = replace_once(text, "提交 HEAD / 分支 / 模板或初始化项目 / 验证环境", "提交 HEAD / 分支 / 项目版本 / 验证环境", rel)
    text = replace_once(text, "`run.py static` 各脚本结果、模板自测通过项", "`run.py static` 各脚本结果、文档钩子与卫生检查结果", rel)
    return text


def tx_tech_debt(text: str, ctx: dict[str, str], rel: str) -> str:
    text, hits = re.subn(r"(?m)^\| 模板自测 \|[^\n]*\n", "", text, count=1)
    if hits != 1:
        raise FinalizeError(f"{rel}: 未找到模板自测基线行。")
    td08 = "| TD-08 | 初始化阶段的品牌占位与业务待办 | 初始化已完成名称、版权与页面文案替换，并清理示例模块与操作指南；标识、背景、加载与空态图形仍沿用基座美术，首页为精简欢迎块与可配置快捷入口，正式业务尚未开工 | 发布前若未换成项目原创品牌资产与真实业务页面，产品辨识度与业务完整度不足 | 由项目负责人提供原创 Logo/背景/徽标并替换 README「初始化待办」列出的资产，按 regression-checklist 确认亮暗与窄窗表现；首页文案与业务模块按 system-design 推进；在此之前文档明确标注占位，不宣称完成品牌设计 |"
    return replace_pattern(text, r"(?m)^\| TD-08 \|[^\n]*$", td08, rel)


def tx_regression_checklist(text: str, ctx: dict[str, str], rel: str) -> str:
    version = ctx["VERSION"]
    text = replace_pattern(text, r"(?m)^# 回归检查清单（.*?）$", f"# 回归检查清单（{ctx['ZH_NAME']}）", rel)
    text = replace_once(text, "项目初始化后的新业务应扩充自己的业务条目，基础治理条目继续保留。", "正式业务模块上线前应扩充对应业务条目，基础治理条目继续保留。", rel)
    old_auto = "- [ ] `python e2e/run.py static` 五项全过；`python .agents/hooks/check_template.py .` 对模板源通过，初始化后的新项目显示已初始化跳过。"
    text = replace_once(text, old_auto, "- [ ] `python e2e/run.py static` 五项全过；文档钩子与钩子自测通过。", rel)
    old_sql = f"`quartz.sql` → 模板增量（源名 `{ctx['SLUG']}_v{version}.sql`，初始化后为 `<slug>_v{version}.sql`）"
    text = replace_once(text, old_sql, "`quartz.sql`（初始化阶段只保留基线，业务增量由项目按版本自行维护）", rel)
    rel = rel
    try:
        text = replace_pattern(text, r"(?m)^- \[ \] 列表加载显示.*$", "- [ ] 列表加载显示当前项目的一笔波纹加载，空结果区分“暂无工单”与“没有符合条件的工单+重置筛选”，接口失败有错误说明与重试；弹窗提交中按钮禁用防重复。", rel)
    except FinalizeError:
        raise FinalizeError(f"{rel}: 未找到列表加载验收条目。")
    new_visual = "- [ ] 登录、注册、锁屏、首页、公告、更新日志、页脚显示当前品牌与版本；登录与注册为居中单卡且无项目介绍，侧栏页脚只写「系统版本 vX.Y.Z」；五皮肤切换时侧栏标识、登录卡标识与浏览器标签页图标同步；默认皮肤使用项目名称后的占位美术，并在 README「初始化待办」登记待替换，替换为原创资产后复验。"
    text = replace_pattern(text, r"(?m)^- \[ \] 登录、注册、锁屏、首页、公告、更新日志、.*$", new_visual, rel)
    new_home = "- [ ] 首页欢迎块精简展示问候、当前皮肤标识、版本与主题按钮；快捷入口为白色胶囊，候选来自当前工号真实可见菜单，配置弹窗可点选、拖动排序、改名、上限 12、全部移除保存后保持为空、恢复默认清除本机记录；不调用未授权业务接口，不显示当前版本范围外的看板或通知轮询角标。"
    text = replace_pattern(text, r"(?m)^- \[ \] 首页欢迎块精简展示.*$", new_home, rel)
    new_admin = "- [ ] 顶栏不再提供操作指南入口，示例模块已清理；系统管理与监控页统一显示页面报头、右侧操作区、筛选带与卡片式表格；参数设置只列 7 项生效参数。"
    text = replace_pattern(text, r"(?m)^- \[ \] 顶栏右侧「操作指南」.*$", new_admin, rel)
    text = replace_once(text, "- [ ] 系统管理 / 系统监控页统一显示页面报头、右侧操作区、筛选带与卡片式表格；顶栏右侧不再出现「系统工具」菜单，参数设置只列 7 项生效参数。\n", "", rel)
    section_eight = """## 八、初始化基线与项目待办

- [ ] 仓库资产与当前项目身份一致：README、AGENTS.md、releaseNotes、版权与部署名均已定制；CHANGELOG 保留初始化来源说明。
- [ ] `doc/system-design/` 已由团队按真实需求重写；`doc/examples/demo-ticket/` 仅作为已移除示例工单的历史参考，未被误称为正式业务设计。
- [ ] 示例模块与操作指南已清理，首页保留为项目品牌下的精简欢迎块与可配置快捷入口；README「初始化待办」中的事项已分派：原创品牌资产替换、真实需求设计、首页文案与业务页面调整、更新说明随业务迭代。
- [ ] 初始质量门禁通过：`python e2e/run.py static` 5 项、文档钩子、前端 lint/typecheck/build、后端单测与打包；真库/浏览器/容器证据另按本清单补验。
- [ ] 团队业务模块按 `system-design` 另立 Task 交付，并同步补充自己的增量 SQL、权限矩阵与静态契约，不留空门禁。"""
    return replace_pattern(text, r"## 八、新项目初始化专项（仅派生项目）\n.*?(?=\n## 十、新场景登记)", section_eight, rel, re.S)


def tx_go_live(text: str, ctx: dict[str, str], rel: str) -> str:
    zh = ctx["ZH_NAME"]
    text = replace_pattern(text, r"(?m)^> 适用于维护者把.*$", f"> 适用于维护者把{zh}投入可用环境前的逐项确认。只列检查项，不包含自动执行服务器操作；推送、发布、部署与不可逆操作须按仓库红线取得明确授权。未执行项写明原因，不默认勾选。", rel)
    version_bullet = "- [ ] 版本号在 `backend/pom.xml`、`frontend/package.json`、`frontend/src/settings.ts`、`frontend/src/config/releaseNotes.ts` 四处一致；版本范围与实际交付内容相符。"
    text = replace_pattern(text, r"(?m)^- \[ \] 版本号在 `backend/pom\.xml`.*$", version_bullet, rel)
    text = replace_once(text, "本模板默认不自动合入 `main`。", "默认不自动合入 `main`。", rel)
    quality = "- [ ] `python e2e/run.py static` 全过、文档钩子与版本标注/CSV 钩子自测通过。"
    text = replace_pattern(text, r"(?m)^- \[ \] `python e2e/run\.py static` 全过、.*?$", quality, rel)
    old_brand = f"- [ ] 新项目已换原创品牌资产与用户可见默认文案，没有误留{zh} Logo/背景/名称或 {ctx['AUTHOR']} 版权（CHANGELOG 模板溯源除外）；如仍有占位美术，维护者知情并登记。"
    new_brand = "- [ ] 已替换为项目原创品牌资产与最终用户文案；如初始化阶段仍使用占位美术，已在 README「初始化待办」与技术债登记，未对外宣称已完成品牌设计。"
    text = replace_once(text, old_brand, new_brand, rel)
    text = replace_once(text, "（模板不自动提供）", "（仓库不自动提供）", rel)
    text = replace_pattern(text, r"(?m)^- \[ \] 模板自身保留示例工单与操作指南.*$", "- [ ] 示例模块与操作指南已清理且无死引用；首页保留并在项目品牌下可正常渲染；正式业务模块范围与设计真源一致。", rel)
    text = replace_pattern(text, r"(?m)^- \[ \] 专用 MySQL 8 空库顺序执行三份 SQL.*$", "- [ ] 专用 MySQL 8 空库顺序执行两份基线 SQL 成功，基线表数量、内置管理员工号 `B0001` 与角色符合数据字典；业务增量由项目自行补测幂等。".replace("{{SLUG}}", ctx["SLUG"]), rel)
    text = replace_pattern(text, r"(?m)^- \[ \] 对实际运行实例跑通登录/退出/验证码.*$", "- [ ] 对实际运行实例跑通登录/退出/验证码、通用系统管理各页读取与按钮权限、公告已读、锁屏、主题皮肤切换（含标签页图标同步）、首页快捷入口配置与更新日志。", rel)
    text = replace_once(text, "管理员首次登录改密方式、示例角色绑定步骤、已知限制与问题反馈渠道", "管理员首次登录改密方式、工号角色绑定步骤、已知限制与问题反馈渠道", rel)
    sync = "- [ ] 若调整了项目名/服务名/DB 或增量 SQL 文件名，Compose 项目名、服务名、卷名、Nginx 上游、外置配置、SQL 挂载与 README 已同步，配置可正常渲染。"
    text = replace_pattern(text, r"(?m)^- \[ \] 若新项目改了 slug/服务名/DB.*$", sync, rel)
    return text


def tx_local_rebuild(text: str, ctx: dict[str, str], rel: str) -> str:
    slug, version = ctx["SLUG"], ctx["VERSION"]
    text = replace_once(text, "模板不提供自动备份、升级或组织初始化脚本。", "仓库不提供自动备份、升级或组织初始化脚本。", rel)
    text = replace_once(text, f"（模板默认 `{slug}`，初始化后为新项目 slug）", f"（当前项目默认 `{slug}`）", rel)
    old_sql = f"（模板源增量文件名为 `{slug}_v{version}.sql`，初始化后为 `<slug>_v{version}.sql`；均使用 UTF-8 客户端）"
    text = replace_once(text, old_sql, f"（增量文件为 `{ctx['SQL_FILE']}`；均使用 UTF-8 客户端）", rel)
    text = replace_once(text, "模板 0.1.0 当前参考", f"当前初始化版本 {version} 参考", rel)
    return text


def tx_deployment(text: str, ctx: dict[str, str], rel: str) -> str:
    slug = ctx["SLUG"]
    text = replace_once(text, "> 模板只提供从源码构建的最小四服务编排", "> 仓库提供从源码构建的最小四服务编排", rel)
    text = replace_once(text, f"模板默认 {slug}", f"项目默认 {slug}", rel)
    text = replace_once(text, "（初始化项目后第三份文件名随 slug 改名）", "", rel)
    text = replace_once(text, "生产迁移不在模板范围", "生产迁移不在当前版本范围", rel)
    text = replace_once(text, "修改服务名/项目 slug 时同步", "修改服务名或项目名时同步", rel)
    return text


DOC_TRANSFORMS = {
    "doc/system-develop/project-development.md": tx_project_development,
    "doc/system-develop/testing-strategy.md": tx_testing_strategy,
    "doc/system-develop/tech-debt.md": tx_tech_debt,
    "doc/system-develop/regression-checklist.md": tx_regression_checklist,
    "doc/system-develop/go-live-checklist.md": tx_go_live,
    "doc/system-develop/local-rebuild.md": tx_local_rebuild,
    "doc/system-develop/deployment.md": tx_deployment,
}


def rewrite_ci(root: Path, ctx: dict[str, str], plan: Plan) -> None:
    rel = ".github/workflows/ci.yml"
    text = read(root, rel)
    header = "# " + ctx["ZH_NAME"] + " 持续集成流水线：\n# repo-gate（文档钩子/钩子自测/静态契约）、backend（单测/打包/覆盖率汇总）、frontend（lint/typecheck/build/Compose 配置）、\n# hygiene（卫生扫描与版本一致性）。"
    text = replace_pattern(text, r"# [^\n]*模板自身与派生项目共用主体流水线：\n# [^\n]*\n# [^\n]*", header, rel)
    text = replace_pattern(text, r"  template-selftest:\n.*?(?=  backend:\n)", "", rel, re.S)
    old_assets = " .agents/hooks/test_check_version_annotations.py .agents/hooks/check_template.py .agents/skills/project-init/SKILL.md"
    text = replace_once(text, old_assets, " .agents/hooks/test_check_version_annotations.py", rel)
    old_forbidden = r"\.(pem|key|p12|jks|pyc)$|(^|/)doc/admin-template(/|$)|(^|/)NOTICE$'; then"
    text = replace_once(text, old_forbidden, r"\.(pem|key|p12|jks|pyc)$'; then", rel)
    text = replace_once(text, "      - name: Version metadata stays aligned and template provenance is clean\n", "      - name: Version metadata stays aligned with Chinese changelog\n", rel)
    text = replace_pattern(text, r"          if \(fs\.existsSync\('\.template-version'\)\) \{\n.*?\n          \}\n", "", rel, re.S)
    old_cl = "          if (!cl.startsWith('# 变更日志') || !cl.includes('" + ctx["ZH_NAME"] + "模板自身')) { console.error('CHANGELOG must be Chinese template changelog'); process.exit(1) }"
    new_cl = "          if (!cl.startsWith('# 变更日志')) { console.error('CHANGELOG must start with Chinese title'); process.exit(1) }"
    text = replace_once(text, old_cl, new_cl, rel)
    old_extra = "          if (fs.existsSync('NOTICE') || fs.existsSync('doc/admin-template')) { console.error('Removed private/template extras must not return'); process.exit(1) }\n"
    text = replace_once(text, old_extra, "", rel)
    plan.writes[rel] = text


def rewrite_hooks_readme(root: Path, plan: Plan) -> None:
    rel = ".agents/hooks/README.md"
    text = read(root, rel)
    marker = "## check_template.py"
    index = text.find(marker)
    if index < 0 or text.count(marker) != 1:
        raise FinalizeError(f"{rel}: 未找到模板自测说明锚点。")
    # 小节前的分隔空行一并去掉，保留其他钩子说明。
    plan.writes[rel] = text[:index].rstrip() + "\n"


def update_changelog(root: Path, ctx: dict[str, str], plan: Plan) -> None:
    rel = "CHANGELOG.md"
    text = read(root, rel)
    needle = "并替换默认品牌文案、版权信息与项目元数据。\n"
    addition = "- 完成初始化收尾：生成项目说明、协作规范、用户更新说明与设计待办骨架，示例参考设计归档到 `doc/examples/demo-ticket/`；品牌美术仍为初始化阶段占位，待项目原创资产替换。\n"
    if addition in text:
        raise FinalizeError(f"{rel}: 收尾条目已存在，项目可能已收尾。")
    plan.writes[rel] = replace_once(text, needle, needle + addition, rel)


def build_plan(root: Path, ctx: dict[str, str]) -> Plan:
    plan = Plan()
    plan.writes.update(generated_docs(ctx))
    plan.writes.update(skeleton_docs(ctx))
    rewrite_home(root, ctx, plan)
    cleanup_guide(root, plan)
    cleanup_demo(root, ctx, plan)
    sanitize_baseline_seed(root, ctx, plan)
    rewrite_package(root, ctx, plan)
    for rel, transform in DOC_TRANSFORMS.items():
        text = read(root, rel)
        plan.writes[rel] = transform(text, ctx, rel)
    rewrite_ci(root, ctx, plan)
    rewrite_hooks_readme(root, plan)
    update_changelog(root, ctx, plan)
    for name in SD_FILES:
        src = f"doc/system-design/{name}"
        if not (root / src).is_file():
            raise FinalizeError(f"缺少待归档的示例设计：{src}")
        dst = f"doc/examples/demo-ticket/{name}"
        if (root / dst).exists():
            raise FinalizeError(f"示例参考目录已存在，拒绝覆盖：{dst}")
        plan.moves.append((src, dst))
    plan.deletes.append(".agents/hooks/check_template.py")
    plan.deletes.append("CONTRIBUTING.md")
    plan.deletes.append(f"{ISSUE_DIR}/config.yml")
    plan.deletes.append(STATE_REL)
    plan.delete_dirs.append(".agents/skills/project-init")
    # 模板自身的历史版本归档不继承给新项目：只清空文件，保留两个归档目录供新项目从零积累。
    archive_root = root / "doc" / "history-version"
    if archive_root.is_dir():
        for archived in sorted(archive_root.rglob("*")):
            if archived.is_file():
                plan.deletes.append(archived.relative_to(root).as_posix())
    return plan


def iter_project_text_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.is_file() and (path.suffix.lower() in TEXT_EXTS or name in TEXT_NAMES or name.startswith("Dockerfile")):
                yield path.relative_to(root).as_posix(), path


def scan_final_state(root: Path, plan: Plan) -> list[str]:
    """在内存中检查写入后的文本，避免写完才发现残留。"""
    hits: list[str] = []
    deletes = set(plan.deletes)
    delete_prefixes = tuple(d.rstrip("/") + "/" for d in plan.delete_dirs)
    moves = dict(plan.moves)
    patterns = [(p, re.compile(p)) for p in STALE_PATTERNS]
    checked: set[str] = set()

    def inspect(final_rel: str, content: str) -> None:
        if final_rel == "CHANGELOG.md":
            return
        key = final_rel
        if key in checked:
            return
        checked.add(key)
        for token in BRAND_TOKENS:
            if token in content:
                hits.append(f"{final_rel}: 仍含模板品牌 {token!r}")
                break
        # 机制引用只检查治理文档、脚本与模板产出，避免把业务源码里“模板”一词的正常用法误报。
        governance = final_rel in {"README.md", "AGENTS.md"} or final_rel.startswith((".agents/", ".github/", "doc/", "e2e/"))
        if not governance:
            return
        for label, pattern in patterns:
            if pattern.search(content):
                hits.append(f"{final_rel}: 仍含模板机制引用 {label!r}")

    for rel, text in plan.writes.items():
        inspect(rel, text)
    for rel, path in iter_project_text_files(root):
        if rel in deletes or rel.startswith(delete_prefixes):
            continue
        final_rel = moves.get(rel, rel)
        try:
            content = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        inspect(final_rel, content)
    return hits


def apply_plan(root: Path, plan: Plan) -> None:
    for old, new in plan.moves:
        target = root / new
        if target.exists():
            raise FinalizeError(f"目标已存在：{new}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(root / old), str(target))
    for rel, content in plan.writes.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="")
    for rel in plan.deletes:
        path = root / rel
        if path.is_file():
            path.unlink()
    for rel in plan.delete_dirs:
        path = root / rel
        if path.is_dir():
            shutil.rmtree(path)


def main(argv: list[str]) -> int:
    use_utf8_stdio()
    parser = argparse.ArgumentParser(description="慕斯模板初始化第二阶段：生成项目专属文档并清理全部模板入口")
    parser.add_argument("--root", default=".")
    parser.add_argument("--summary", required=True, help="一句话项目定位，用于 README/AGENTS/首页/版本说明")
    parser.add_argument("--tagline", default=None, help="登录页品牌语；省略时使用 --summary")
    parser.add_argument("--release-date", default=date.today().isoformat(), help="初始版本日期 YYYY-MM-DD，默认今天")
    parser.add_argument("--apply", action="store_true", help="写入变更；不加时只做完整预检")
    args = parser.parse_args(argv[1:])
    root = Path(args.root).resolve()
    if not root.is_dir():
        return fail(f"目录不存在：{root}")
    try:
        ctx = load_identity(root, args.summary, args.tagline, args.release_date)
        plan = build_plan(root, ctx)
        hits = scan_final_state(root, plan)
        if hits:
            detail = "\n  - ".join(hits[:20])
            extra = f"\n  ……另有 {len(hits) - 20} 处" if len(hits) > 20 else ""
            raise FinalizeError(f"收尾后仍检测到模板残留，未写入任何文件：\n  - {detail}{extra}")
    except FinalizeError as exc:
        return fail(str(exc))
    print(f"收尾项目：{ctx['ZH_NAME']}（{ctx['EN_NAME']} / {ctx['SLUG']}） v{ctx['VERSION']} · {ctx['RELEASE_DATE']}")
    print(f"定位：{ctx['SUMMARY']}")
    print(f"生成/更新文件：{len(plan.writes)} 个（项目文档、界面文案与用户说明、待办骨架、CI 与钩子说明）")
    print(f"示例参考归档：{len(plan.moves)} 项 -> doc/examples/demo-ticket/")
    print("清理模板内容：示例模块（前后端、SQL、本地场景）、操作指南页面与顶栏入口、模板自身历史版本归档；基线仅保留管理员/根部门；首页随项目保留")
    print(f"删除模板入口：{len(plan.deletes)} 个文件 + {len(plan.delete_dirs)} 个目录（project-init / check_template / 模板 Issue 配置 / 状态 / 示例模块 / 操作指南）")
    print("残留预检：除 CHANGELOG 溯源外无模板品牌或机制引用")
    if not args.apply:
        print("收尾预检完成，未写入。确认后追加 --apply。")
        return 0
    try:
        apply_plan(root, plan)
    except (OSError, FinalizeError) as exc:
        return fail(f"写入阶段出错：{exc}")
    print("初始化收尾完成：项目专属文档已生成，模板入口已移除。")
    print("后续：审查并提交初始化；原创品牌美术与正式业务设计按 README「初始化待办」推进。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
