#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""前端设计系统与关键挂载点静态契约（纯源码扫描，不启动前端）。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FE = ROOT / "frontend"


def read(rel: str) -> str:
    return (FE / rel).read_text(encoding="utf-8-sig")


def main() -> int:
    errors: list[str] = []
    skins = read("src/config/skins.ts")
    expected_skins = ["default", "vanilla", "matcha", "berry", "sea-salt"]
    found = re.findall(r"^\s{4}key: '([^']+)'", skins, re.M)
    if found != expected_skins:
        errors.append(f"皮肤键或顺序不符：{found}")
    primaries = re.findall(r"^\s{4}primary: '(#[0-9A-Fa-f]{6})'", skins, re.M)
    if len(primaries) != 5:
        errors.append(f"五皮肤应各有主色定义，实际 {len(primaries)}")
    for name in expected_skins[1:]:
        for suffix in ("light", "dark"):
            if not (FE / f"src/assets/images/skins/{name}-{suffix}.svg").is_file():
                errors.append(f"缺少皮肤背景 SVG：{name}-{suffix}.svg")
        if not (FE / f"src/assets/logo/{name}.svg").is_file():
            errors.append(f"缺少风味徽记 SVG：{name}.svg")
    for rel in ("src/assets/logo/logo.svg", "public/favicon.svg"):
        if not (FE / rel).is_file():
            errors.append(f"缺少原创品牌资产：{rel}")
    if not list((FE / "src/assets/images").glob("login-*.svg")):
        errors.append("缺少原创登录背景 login-*.svg")
    try:
        skin_css = read("src/assets/styles/skin.scss")
        if "html[data-skin]:not([data-skin='default'])" not in skin_css:
            errors.append("skin.scss 未使用非默认皮肤限定选择器")
    except OSError:
        errors.append("缺少 skin.scss")
    loading = read("src/config/loading.ts")
    if not re.search(r"export const [A-Z0-9_]+_LOADING_SVG\b", loading) or not re.search(r"export const [A-Z0-9_]+_LOADING_VIEW_BOX\b", loading):
        errors.append("config/loading.ts 未导出加载 SVG 与 viewBox 常量")
    main_ts = read("src/main.ts")
    if "app.directive('loading'" not in main_ts or "ElementPlus" not in main_ts:
        errors.append("main.ts 未注册自定义 v-loading")
    directive = next((p for p in (FE / "src/directive").iterdir() if p.is_file() and p.name.lower().endswith("loading.ts")), None)
    directive_src = directive.read_text(encoding="utf-8") if directive else ""
    if not directive or "paintWave" not in directive_src or ".el-loading-spinner .circular" not in directive_src:
        errors.append("未找到复用 Element Plus 遮罩并替换品牌波纹 SVG 的加载指令实现")
    if "setAttribute('element-loading-svg'" in directive_src or 'setAttribute("element-loading-svg"' in directive_src:
        errors.append("加载指令不应向 Element Plus 传入自定义 svg 选项（开发态会触发 innerHTML 覆盖子节点警告），应挂载后替换 DOM")
    html = read("index.html")
    if 'id="loader-wrapper"' not in html or "prefers-reduced-motion" not in (FE / "src/assets/styles/loading.scss").read_text(encoding="utf-8"):
        errors.append("首屏加载器或减少动效退化缺失")
    settings = read("src/settings.ts")
    if "footerContent:" not in settings or "title:" not in settings:
        errors.append("settings.ts 缺少标题或页脚文案")
    releases = read("src/config/releaseNotes.ts")
    if not re.search(r"version: '\d+\.\d+\.\d+'", releases) or "summary:" not in releases:
        errors.append("releaseNotes.ts 缺少当前版本或摘要")
    for vue in (FE / "src").rglob("*.vue"):
        source = vue.read_text(encoding="utf-8")
        # Vue scoped 样式中的 `:global(html.dark) .child` 会被当前 SFC 编译链错误降为 `html.dark`，
        # 把登录页/局部样式泄漏到整个应用（曾导致默认皮肤暗色整页底色变浅）。根状态样式必须整段写入 :global(...) 或独立非 scoped 样式块。
        if re.search(r":global\([^)]*html[^)]*\)\s+[.:#\[]", source):
            errors.append(f"scoped 样式中 :global(html...) 后接了后代选择器：{vue.relative_to(ROOT)}")
    # 首页模板若直接写 kebab-case 组件，必须本地导入或由 main.ts 全局注册；仅注册 PascalCase 不能想当然认为可解析。
    index_vue = read("src/views/index.vue")
    for tag in re.findall(r"<([a-z][a-z0-9]*-[a-z0-9-]+)", index_vue.split("<script", 1)[0]):
        if tag.startswith(("el-", "router-")) or "-changelog" not in tag:
            continue
        pascal = "".join(part.capitalize() for part in tag.split("-"))
        if pascal not in index_vue.split("<script", 1)[1] and f"'{pascal}'" not in main_ts and f'"{pascal}"' not in main_ts:
            errors.append(f"首页使用了未解析的组件 <{tag}>，需本地 import 或全局注册 {pascal}")
    # 登录页未认证即读取注册开关：后端必须精确匿名放行该公开键，不能用通配放开全部系统参数，否则登录页会弹“登录状态已过期”。
    login_vue = read("src/views/login.vue")
    if "getConfigKey('sys.account.registerUser')" in login_vue:
        security = (ROOT / "backend/ruoyi-framework/src/main/java/com/ruoyi/framework/config/SecurityConfig.java").read_text(encoding="utf-8")
        exact = '"/system/config/configKey/sys.account.registerUser"'
        if exact not in security or "HttpMethod.GET, " + exact not in security:
            errors.append("SecurityConfig 未对 GET /system/config/configKey/sys.account.registerUser 做精确匿名放行")
        if '"/system/config/configKey/**"' in security or '"/system/config/**"' in security:
            errors.append("SecurityConfig 不得用通配路径匿名放行全部系统参数")
        if "res.msg" not in login_vue:
            errors.append("登录页读取注册开关需兼容 AjaxResult.success(String) 的 msg 字段")
    # —— 列表布局、空态与用户管理科室能力的回归契约（纯源码，不代替真实服务与浏览器验证）——
    ticket_path = FE / "src/views/demo/ticket/index.vue"
    if ticket_path.is_file():
        ticket = ticket_path.read_text(encoding="utf-8")
        ticket_tpl = ticket.split("<script", 1)[0]
        header = re.search(r"<MoussePageHeader\b[\s\S]*?</MoussePageHeader>", ticket_tpl)
        actions = re.search(r"<template\s+#actions\s*>([\s\S]*?)</template>", header.group(0)) if header else None
        if not actions or not all(token in actions.group(1) for token in ("demo:ticket:add", "openCreate", "新建工单")):
            errors.append("示例工单的“新建工单”应放在 MoussePageHeader 的 #actions 右上角并受 demo:ticket:add 控制")
        ticket_code = re.sub(r"<!--[\s\S]*?-->|/\*[\s\S]*?\*/|//[^\n]*", "", ticket)
        if any(token in ticket_code for token in ("ticket-toolbar", "ticket-table-card", "刷新列表")):
            errors.append("示例工单不应保留私有工具栏、表格卡片包裹或“刷新列表”功能")
        if 'class="ms-filter-form"' not in ticket_tpl or 'class="ms-filter-actions"' not in ticket_tpl:
            errors.append("示例工单筛选带应复用 ms-filter-form 与 ms-filter-actions")
        if not re.search(r"<el-table\s(?![^>]*\bclass=)[^>]*>", ticket_tpl):
            errors.append("示例工单应直接使用不带私有 class 的原生 el-table，复用 ms.scss 公共列表样式")
        if not re.search(r"<MousseEmpty\b[^>]*v-if=\"!loading\"", ticket_tpl):
            errors.append("示例工单空态应在加载完成后复用 MousseEmpty")

    empty_path = FE / "src/components/MousseEmpty/index.vue"
    if empty_path.is_file():
        empty = empty_path.read_text(encoding="utf-8")
        art = re.search(r"<svg\b[^>]*class=\"ms-empty-art\"[\s\S]*?</svg>", empty)
        if not art or len(re.findall(r"<rect\b", art.group(0))) < 2 or "<ellipse" not in art.group(0) or "stroke-dasharray" not in art.group(0):
            errors.append("MousseEmpty 应内嵌叠放的表格卡片矢量插画（背卡、主卡、落影与虚线行）")
        if any(token in empty.lower() for token in ("甜品", "奶油杯", "dessert", "cupcake")):
            errors.append("MousseEmpty 不应再使用甜品杯/纸杯蛋糕母题")
    for vue in (FE / "src").rglob("*.vue"):
        # 统一空态插画：允许封装组件内部使用 el-empty 承载文案，其他页面直接复用 MousseEmpty。
        if "<el-empty" in vue.read_text(encoding="utf-8") and not vue.parent.name.endswith("Empty"):
            errors.append(f"页面空态应复用 MousseEmpty，不直接使用原生 el-empty：{vue.relative_to(ROOT)}")

    user_path = FE / "src/views/system/user/index.vue"
    if user_path.is_file():
        user = user_path.read_text(encoding="utf-8")
        user_tpl, user_script = user.split("<script", 1)
        if not re.search(r'<el-form-item\s+label="科室"\s+prop="deptId">\s*<el-tree-select\s+v-model="queryParams\.deptId"', user_tpl):
            errors.append("用户管理筛选应提供“科室”树选择并绑定 queryParams.deptId")
        if not re.search(r'<el-form-item\s+label="角色">\s*<el-select\s+v-model="roleKey"', user_tpl) or "roleFilterOptions" not in user_tpl:
            errors.append("用户管理筛选应提供“角色”下拉并绑定 roleKey / roleFilterOptions")
        for label, key, prop in (("部门", "topDeptName", "topDeptName"), ("科室", "deptName", "dept.deptName")):
            if not re.search(rf'<el-table-column\s+label="{label}"[^>]*key="{key}"[^>]*prop="{re.escape(prop)}"', user_tpl):
                errors.append(f"用户列表缺少“{label}”列（{prop}）")
        if not all(token in user_script for token in ("roleKeys: roleKey.value", "listUser(buildListParams())", 'proxy.download("system/user/export", buildListParams()')):
            errors.append("用户列表与导出应共用 buildListParams()，角色筛选合入 params.roleKeys")
        if not re.search(r"response\.data\s*!==\s*undefined[\s\S]*?response\.msg", user_script):
            errors.append("用户新增初始密码需兼容 AjaxResult.success(String) 的 msg 字段")

    mapper_path = ROOT / "backend/ruoyi-system/src/main/resources/mapper/system/SysUserMapper.xml"
    if mapper_path.is_file():
        mapper = mapper_path.read_text(encoding="utf-8-sig")
        select = re.search(r'<select id="selectUserList"[\s\S]*?</select>', mapper)
        body = select.group(0) if select else ""
        if not all(token in body for token in ("params.roleKeys", "EXISTS (", "find_in_set(filter_r.role_key, #{params.roleKeys})", "filter_r.del_flag = '0'", "filter_r.status = '0'")):
            errors.append("用户列表 Mapper 需用 EXISTS 按启用且未删除角色的 role_key 过滤 params.roleKeys")
        if not ("params.roleKeys" in body and "${params.dataScope}" in body[body.find("params.roleKeys"):]):
            errors.append("角色筛选必须放在数据范围过滤之前，保持原有数据范围约束")

    for item in errors:
        print(f"[frontend] {item}", file=sys.stderr)
    if errors:
        return 1
    print(f"[frontend] 皮肤 {len(found)} 套、主色 {len(primaries)} 个、加载/空态、列表布局与用户科室能力静态契约通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
