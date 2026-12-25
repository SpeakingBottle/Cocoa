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
    if not directive or "paintSwirl" not in directive_src or ".el-loading-spinner .circular" not in directive_src:
        errors.append("未找到复用 Element Plus 遮罩并替换慕斯漩涡 SVG 的加载指令实现")
    if "setAttribute('element-loading-svg'" in directive_src or 'setAttribute("element-loading-svg"' in directive_src:
        errors.append("加载指令不应向 Element Plus 传入自定义 svg 选项（开发态会触发 innerHTML 覆盖子节点警告），应挂载后替换 DOM")
    html = read("index.html")
    if 'id="loader-wrapper"' not in html or "prefers-reduced-motion" not in (FE / "src/assets/styles/loading.scss").read_text(encoding="utf-8"):
        errors.append("首屏加载器或减少动效退化缺失")
    if "MOUSSE_LOADING" in loading:
        # 模板源/初始化副本都允许，常量前缀由品牌初始化器统一替换；此处只确认导出模式。
        pass
    settings = read("src/settings.ts")
    if "footerContent:" not in settings or "title:" not in settings:
        errors.append("settings.ts 缺少标题或页脚文案")
    releases = read("src/config/releaseNotes.ts")
    if not re.search(r"version: '\d+\.\d+\.\d+'", releases) or "summary:" not in releases:
        errors.append("releaseNotes.ts 缺少当前版本或摘要")
    # 旧业务页头 teleport 目标已移除，原生页面不得再引用。
    for vue in (FE / "src").rglob("*.vue"):
        source = vue.read_text(encoding="utf-8")
        if "ms-admin-header-actions" in source:
            errors.append(f"仍引用已移除的业务页头插槽：{vue.relative_to(ROOT)}")
        if re.search(r"<qa-|from ['\"]@/.*qa", source):
            errors.append(f"仍残留原业务组件引用：{vue.relative_to(ROOT)}")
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
    for item in errors:
        print(f"[frontend] {item}", file=sys.stderr)
    if errors:
        return 1
    print(f"[frontend] 皮肤 {len(found)} 套、主色 {len(primaries)} 个、加载/空态/组件引用静态契约通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
