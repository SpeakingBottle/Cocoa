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
DEPLOY_PROFILE_REL = "deploy/target.local.env"
DEPLOY_PROFILE_TEMPLATE_REL = "deploy/target.local.env.example"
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
    "frontend/src/config/releaseNotes.ts": "releaseNotes.ts.tmpl",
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
        if isinstance(value, str):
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


def apply_deploy_options(ctx: dict[str, object], args: argparse.Namespace) -> None:
    """校验初始化访谈得到的非敏感部署信息；不接收或写入任何口令/私钥正文。"""
    target = args.deploy_target
    labels = {"server": "已有可用服务器", "none": "暂无可用服务器", "undecided": "部署目标尚未确认"}
    notes = {
        "server": "已有可用服务器：非敏感目标已记录在本机 `deploy/target.local.env`（不入库）；部署前按 `doc/system-develop/deployment.md` 做只读核查并向用户确认范围，当前尚未执行真实部署。",
        "none": "暂无可用服务器：当前仅做本地开发与验证；本机 `deploy/target.local.env` 状态为 `none`，未执行真实部署。",
        "undecided": "部署目标尚未确认：本机 `deploy/target.local.env` 状态为 `undecided`；未执行真实部署，确认服务器情况后再按部署手册推进。",
    }
    raw = {
        "DEPLOY_HOST": args.deploy_host,
        "DEPLOY_SSH_USER": args.deploy_ssh_user,
        "DEPLOY_SSH_KEY_REF": args.deploy_ssh_key_ref,
        "DEPLOY_DOMAIN": args.deploy_domain,
        "DEPLOY_DIR": args.deploy_dir,
        "DEPLOY_SSH_PORT": str(args.deploy_ssh_port) if args.deploy_ssh_port is not None else None,
        "DEPLOY_RUNTIME": args.deploy_runtime,
    }
    values: dict[str, str] = {}
    for key, value in raw.items():
        if value is None:
            continue
        cleaned = str(value).strip()
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in cleaned):
            raise FinalizeError(f"{key} 不能包含换行或控制字符。")
        if len(cleaned) > 300:
            raise FinalizeError(f"{key} 过长（最多 300 字符）；这里只记录定位信息，不粘贴密钥、证书或长文本。")
        lowered = cleaned.lower()
        if "-----begin" in lowered or "private key" in lowered or lowered.startswith(("bearer ", "ghp_", "github_pat_")):
            raise FinalizeError(f"{key} 看起来包含密钥/令牌正文；拒绝写入，只允许本机路径引用或非敏感定位值。")
        values[key] = cleaned
    if target != "server" and values:
        raise FinalizeError("只有 --deploy-target server 才能同时提供主机、SSH、域名、运行时或目录信息；其他状态请只记录目标状态。")
    if values.get("DEPLOY_SSH_PORT"):
        port = values["DEPLOY_SSH_PORT"]
        if not port.isdigit() or not 1 <= int(port) <= 65535:
            raise FinalizeError("--deploy-ssh-port 应为 1–65535 的整数。")
    if values.get("DEPLOY_RUNTIME") and values["DEPLOY_RUNTIME"] not in {"docker-compose", "docker-no-compose", "none", "unknown"}:
        raise FinalizeError("--deploy-runtime 只接受 docker-compose / docker-no-compose / none / unknown。")
    if values.get("DEPLOY_DOMAIN") and not re.fullmatch(r"[A-Za-z0-9.-]+", values["DEPLOY_DOMAIN"]):
        raise FinalizeError("--deploy-domain 应为域名或主机名（不含协议、路径、端口或空白）；公开地址请在部署目标档案的 DEPLOY_PUBLIC_URL 中填写。")
    ctx["DEPLOY_TARGET"] = target
    ctx["DEPLOY_TARGET_LABEL"] = labels[target]
    ctx["DEPLOY_TARGET_NOTE"] = notes[target]
    ctx["DEPLOY_VALUES"] = values


def render_deploy_profile(root: Path, ctx: dict[str, object]) -> str:
    """以受跟踪占位示例为骨架生成本机目标档案；输出路径必须保持被忽略。"""
    text = read(root, DEPLOY_PROFILE_TEMPLATE_REL)
    updates = {"DEPLOY_TARGET": str(ctx["DEPLOY_TARGET"])}
    updates.update(ctx.get("DEPLOY_VALUES", {}))  # type: ignore[arg-type]
    for key, value in updates.items():
        text, hits = re.subn(rf"(?m)^{re.escape(key)}=.*$", lambda _m, k=key, v=value: f"{k}={v}", text, count=1)
        if hits != 1:
            raise FinalizeError(f"{DEPLOY_PROFILE_TEMPLATE_REL}: 缺少唯一字段 {key}")
    return f"# 初始化访谈记录：{ctx['DEPLOY_TARGET_NOTE']}\n" + text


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


# 根仓库的通用活文档就是派生项目的文档来源；只在确有项目差异的位置使用显式区块。
SHARED_DOCS = (
    "AGENTS.md",
    "README.md",
    "doc/system-develop/project-development.md",
    "doc/system-develop/testing-strategy.md",
    "doc/system-develop/deployment.md",
    "doc/system-develop/local-rebuild.md",
    "doc/system-develop/regression-checklist.md",
    "doc/system-develop/go-live-checklist.md",
    "e2e/README.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
)
INIT_DROP_RE = re.compile(r"(?ms)^[ \t]*<!-- init:drop -->[ \t]*\n.*?^[ \t]*<!-- /init:drop -->[ \t]*\n?")
INIT_REPLACE_RE = re.compile(r'(?s)<!-- init:replace id="(?P<id>[a-z0-9-]+)" -->.*?<!-- /init:replace -->')
INIT_MARKER_RE = re.compile(r"<!--\s*/?init:(?:drop|replace)")

# 根文档里的 init:replace 区块在模板源展示慕斯自身口径，收尾时整块替换为项目口径。
INIT_SNIPPETS: dict[str, str] = {
    "deploy-target-note": "{{DEPLOY_TARGET_NOTE}}",
    "project-dev-intro": "{{ZH_NAME}}（{{EN_NAME}}）当前处于初始化阶段：通用后台基座与治理资产可运行，正式业务尚未开工；先按 `system-design` 技能产出并确认设计，再另立 Task 实现。",
    "project-dev-branch": "- **分支、部署与发布**：本项目集成分支是自己的 `main`，从它拉 `feature/vX.Y.Z` / `fix/vX.Y.Z`。固定阶段顺序为人工复核 → 全面审查 → 系统部署 → 版本归档 → 版本发布：人工复核确认后先全面审查，通过后紧接系统部署（仅针对已确认目标实际部署并验证，无目标时如实记录未部署），随后归档并自动推送版本分支、tag、GitHub Release、合回 `main`。系统部署与版本发布是不同阶段，发布脚本不连接服务器。",
    "readme-tagline": '''<p align="center">{{TAGLINE}}</p>''',
    "readme-intro": """> {{SUMMARY}}

{{ZH_NAME}}当前处于**初始化阶段**：通用后台基座与工程治理骨架已可运行，用于承载后续真实业务；示例模块与操作指南已在初始化收尾时清理，首页与通用后台基座保留。正式业务模块与原创品牌视觉仍按下方待办推进，产品版本为 `{{VERSION}}`。

- **通用后台**：保留用户、角色、菜单、部门、岗位、字典、参数、通知公告（含已读）、操作与登录日志、在线用户、定时任务、缓存与服务监控。
- **界面与外观**：居中单卡登录、可选注册、锁屏与可配置快捷入口的首页；五套皮肤均支持亮色、暗色与跟随系统，提供加载、空态、更新日志和响应式窄窗口。
- **工程治理**：`AGENTS.md` 统一协作规则与文档导航，人工复核为交付硬门禁，配套设计技能、文档钩子、静态契约、质量规则与 CI。""",
    "readme-deploy-note": "{{DEPLOY_TARGET_NOTE}}",
    "readme-workflow": """1. **需求与设计**：使用 `system-design` 技能，把范围、数据字典、页面设计、业务流程与权限矩阵写入 `doc/system-design/`，再形成 Task 化的实现指南。
2. **版本准备**：上一版本发布并归档后，从 **`main`** 拉出 `feature/vX.Y.Z`（功能）或 `fix/vX.Y.Z`（修复），不使用单独的 `vX.Y.Z` 作为开发分支。同步产品版本号，并在 `CHANGELOG.md` 记录待发布变更。
3. **开发实现**：按实现指南逐 Task 编码，每个 Task 完成即本地提交，提交信息形如 `vX.Y.Z: TaskN 摘要`。只跑受影响测试；修 bug 先补能复现问题的回归断言；开发期不提前推送功能分支。
4. **人工复核**：在可运行实例上由真实使用者复核主流程、关键负向场景与界面观感。自动化不能替代这一步；反馈作为本版变更处理，修复后重跑受影响检查并请用户复验。
5. **全面审查**：人工复核确认后冻结本次候选代码并自查全部变更；在最终代码上运行全量后端测试与打包、前端 lint/typecheck/生产构建、静态契约、Compose 配置，以及适用的真实数据库、E2E、浏览器验收与回归清单，核对设计文档、开发文档、用户更新说明与实际实现同口径。审查发现问题先修复并复跑；涉及用户可见行为的变化必须回到人工复核。
6. **系统部署**：全面审查通过后紧接系统部署。由实施者按[部署手册](doc/system-develop/deployment.md)只读核查本机目标档案，说明目标主机、部署目录、端口/域名、数据卷与可能中断，并在已确认范围及授权内备份、构建或更新，完成健康检查、登录、数据持久化等部署验证。没有服务器信息、目标未确定或用户未要求部署时，在本阶段明确记录“未部署”及原因后结束。系统部署是独立阶段，不随版本发布脚本自动发生；口令、私钥正文与 Token 不进入对话、仓库或目标档案。
7. **版本归档**：系统部署阶段结束后冻结版本、集中收口文档：同步设计、开发文档、用户更新说明与 `CHANGELOG.md`，在实现指南与测试报告中补齐最终计数、产物、人工复核结论及实际部署或未部署记录；将进行中的实现指南与测试报告移入 `doc/history-version/`。若发现必须改代码或测试，退回实现与全面审查，并重新确认部署状态。
8. **版本发布**：人工复核已确认、全面审查通过、系统部署阶段已有结论且版本归档提交完成后，发布是已长期授权的自动收尾：推送版本分支，创建并推送 annotated tag，按 `CHANGELOG.md` 创建 GitHub Release，自动发布并合回 `main`，再核对远端与 CI，无需另行请示。不能以发布授权绕过人工复核、全面审查或系统部署；远端功能分支不自动删除。""",
    "readme-init-todo": """## 初始化待办（交付前处理）

- [ ] **原创品牌资产**：当前 Logo、favicon、四枚装饰徽记、皮肤背景、登录背景、加载与空态图形仍沿用基座美术，仅完成文字与引用替换。请提供项目自己的原创 SVG，替换 `frontend/src/assets/logo/*`、`frontend/public/favicon.svg`、`frontend/src/assets/images/skins/*`、`frontend/src/assets/images/{{LOGIN_SVG}}` 及加载/空态图形，并同步更新 `doc/system-design/02-page-design.md`。
- [ ] **默认头像与版权素材**：默认用户头像为基座带入的晚霞照片，个人上传头像始终优先；若项目品牌或版权要求不同，请将 `frontend/src/assets/images/profile.jpg` 换成团队有权使用的方形图片，无需改动用户数据。
- [ ] **真实需求设计**：按 `system-design` 技能，把 `doc/system-design/` 的四份待办骨架写成{{ZH_NAME}}的真实数据字典、页面设计、业务流程与权限矩阵；`doc/examples/demo-ticket/` 仅作历史参考。
- [ ] **首页与用户说明**：首页保留精简欢迎块与按当前工号可见菜单过滤的快捷入口，可在 `frontend/src/views/index.vue` 按业务调整；操作指南已清理，请按需另建帮助页面。`frontend/src/config/releaseNotes.ts` 与 `package.json` 描述目前是初始化初稿，随真实功能上线持续改写，只描述已交付能力。
- [ ] **部署与验收**：首次部署替换所有占位密钥并改默认口令；部署前核对 `deploy/target.local.env`（仅本机，不入库）或补齐访谈确认的目标信息，按 `doc/system-develop/deployment.md` 执行。在真实数据库、浏览器与可用 Docker 环境完成人工复核，按 `doc/system-develop/regression-checklist.md` 留证并写入测试报告；未部署时不得写成已上线。""",
    "agents-positioning": "- **定位**：{{ZH_NAME}}（{{EN_NAME}}）是{{SUMMARY}}。当前处于初始化阶段：通用后台基座与治理资产可运行，正式业务尚未开工，品牌视觉按 README「初始化待办」逐步替换；新需求先按 `system-design` 技能产出并确认设计，再另立 Task 实现。",
    "agents-release-flow": "- **提交、发布与仓库设置**：开发期仅本地提交，不提前 push 功能分支。人工复核确认后依次完成全面审查、系统部署（针对已确认目标实际部署并验证，或无目标时如实记录未部署）与版本归档；归档完成后，版本发布按④⑧自动执行：推送发布分支、打并推送 tag、从 `CHANGELOG.md` 创建 GitHub Release、合回本项目集成分支 `main` 并核对结果，无需另行授权。除此之外的推送、修改仓库可见性/保护规则、删除远端分支仍需单独确认。",
    "agents-branch-flow": "- **{{ZH_NAME}}的集成分支是自己的 `main`**：功能从 `main` 拉 `feature/vX.Y.Z`，修复从 `main` 拉 `fix/vX.Y.Z`；不在共享分支上直接堆叠未确认改动，也不沿用基座仓库的维护分支名。不得用单独的 `vX.Y.Z` 代替功能分支名。",
    "agents-deploy-note": "- **目标与结论**：初始化访谈记录：{{DEPLOY_TARGET_NOTE}} 部署依据只有 `doc/system-develop/deployment.md`。初始化访谈记录是否已有服务器及非敏感环境信息；已有服务器时目标保存在本机被忽略的 `deploy/target.local.env`，仓库只有占位示例。口令、私钥正文、Token 不进入对话记录、仓库或目标档案。没有服务器信息、目标未确定或用户未要求部署时，在实现指南、测试报告和交付记录中明确写“未部署”及原因后结束本阶段，不擅自连接、购买或修改服务器。",
    "agents-release-target": "- **顺序**：确认版本元数据四处一致 → 推送当前版本分支 → 在归档提交上创建并推送 `vX.Y.Z` tag → 用 `CHANGELOG.md` 对应版本节创建 GitHub Release → **合回{{ZH_NAME}}的 `main` 并确认远端提交与 CI**。远端功能分支不自动删除；发布脚本不执行真实服务器部署。",
}
# 每份共享文档必须出现的替换区块，防止根文档改动时悄悄丢掉派生口径。
SHARED_DOC_BLOCKS: dict[str, frozenset[str]] = {
    "AGENTS.md": frozenset({"agents-positioning", "agents-release-flow", "agents-branch-flow", "agents-deploy-note", "agents-release-target"}),
    "README.md": frozenset({"readme-tagline", "readme-intro", "readme-deploy-note", "readme-workflow", "readme-init-todo"}),
    "doc/system-develop/project-development.md": frozenset({"project-dev-intro", "deploy-target-note", "project-dev-branch"}),
    "doc/system-develop/deployment.md": frozenset({"deploy-target-note"}),
}
SHARED_DOC_DROPS = {"README.md": 1, "doc/system-develop/project-development.md": 1}


def transform_shared_doc(text: str, ctx: dict[str, str], rel: str) -> str:
    """原地派生共享文档：删除模板专用区块，替换少量项目化区块，其余正文与根仓库单一同源。"""
    if not text.strip():
        raise FinalizeError(f"{rel}: 源文档为空，拒绝派生。")
    found: list[str] = []

    def replace_block(match: re.Match[str]) -> str:
        ident = match.group("id")
        found.append(ident)
        if ident not in INIT_SNIPPETS:
            raise FinalizeError(f"{rel}: 未知初始化区块 {ident}")
        return render(INIT_SNIPPETS[ident], ctx, f"{rel}#{ident}")

    result = INIT_REPLACE_RE.sub(replace_block, text)
    dropped = len(INIT_DROP_RE.findall(text))
    if dropped != SHARED_DOC_DROPS.get(rel, 0):
        raise FinalizeError(f"{rel}: init:drop 区块数量不符，期望 {SHARED_DOC_DROPS.get(rel, 0)}，实际 {dropped}")
    result = INIT_DROP_RE.sub("", result)
    if INIT_MARKER_RE.search(result):
        raise FinalizeError(f"{rel}: 存在未闭合或不支持的初始化区块标记")
    expected = SHARED_DOC_BLOCKS.get(rel, frozenset())
    if len(found) != len(set(found)):
        raise FinalizeError(f"{rel}: 初始化区块重复：{found}")
    if set(found) != set(expected):
        missing = sorted(set(expected) - set(found))
        extra = sorted(set(found) - set(expected))
        raise FinalizeError(f"{rel}: 初始化区块与约定不一致，缺少 {missing}，多出 {extra}")
    result = re.sub(r"\n{3,}", "\n\n", result).strip("\n") + "\n"
    return result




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
    if (root / DEPLOY_PROFILE_REL).exists():
        raise FinalizeError(f"已存在本机部署目标档案 {DEPLOY_PROFILE_REL}，拒绝覆盖；请先将其移出仓库/临时备份，再重新预检。")
    plan.writes[DEPLOY_PROFILE_REL] = render_deploy_profile(root, ctx)
    rewrite_home(root, ctx, plan)
    cleanup_guide(root, plan)
    cleanup_demo(root, ctx, plan)
    sanitize_baseline_seed(root, ctx, plan)
    rewrite_package(root, ctx, plan)
    for rel in SHARED_DOCS:
        plan.writes[rel] = transform_shared_doc(read(root, rel), ctx, rel)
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
    parser.add_argument("--deploy-target", choices=["server", "none", "undecided"], default="undecided", help="访谈得到的服务器情况：server 已有可用服务器 / none 暂无 / undecided 未确认")
    parser.add_argument("--deploy-host", help="仅 server：公网主机名或 IP；只写入本机忽略的部署档案")
    parser.add_argument("--deploy-ssh-port", type=int, help="仅 server：SSH 端口，默认 22")
    parser.add_argument("--deploy-ssh-user", help="仅 server：SSH 用户")
    parser.add_argument("--deploy-ssh-key-ref", help="仅 server：本机私钥文件路径引用，严禁传入私钥正文")
    parser.add_argument("--deploy-domain", help="仅 server：域名/主机名，不含协议或路径")
    parser.add_argument("--deploy-runtime", choices=["docker-compose", "docker-no-compose", "none", "unknown"], help="仅 server：目标机容器运行时情况")
    parser.add_argument("--deploy-dir", help="仅 server：期望部署目录，如 /opt/项目")
    parser.add_argument("--apply", action="store_true", help="写入变更；不加时只做完整预检")
    args = parser.parse_args(argv[1:])
    root = Path(args.root).resolve()
    if not root.is_dir():
        return fail(f"目录不存在：{root}")
    try:
        ctx = load_identity(root, args.summary, args.tagline, args.release_date)
        apply_deploy_options(ctx, args)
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
