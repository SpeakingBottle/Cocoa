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
    if directive is None or "element-loading-svg" not in directive.read_text(encoding="utf-8"):
        errors.append("未找到注入慕斯加载 SVG 的加载指令实现")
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
    for item in errors:
        print(f"[frontend] {item}", file=sys.stderr)
    if errors:
        return 1
    print(f"[frontend] 皮肤 {len(found)} 套、主色 {len(primaries)} 个、加载/空态/组件引用静态契约通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
