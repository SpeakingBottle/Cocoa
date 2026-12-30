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
    expected_skins = ["default", "amber", "pine", "rose", "indigo"]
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
            errors.append(f"缺少装饰徽记 SVG：{name}.svg")
    for rel in ("src/assets/logo/logo.svg", "public/favicon.svg"):
        if not (FE / rel).is_file():
            errors.append(f"缺少原创品牌资产：{rel}")
    if not list((FE / "src/assets/images").glob("login-*.svg")):
        errors.append("缺少原创登录背景 login-*.svg")
    try:
        skin_css = read("src/assets/styles/skin.scss")
        if "html[data-skin]:not([data-skin='default'])" not in skin_css:
            errors.append("skin.scss 未使用非默认皮肤限定选择器")
        sidebar_rule = re.search(r"#app \.sidebar-container \{([^}]*)\}", skin_css)
        sidebar_css = sidebar_rule.group(1) if sidebar_rule else ""
        if "inset -1px 0 0 var(--ms-skin-hairline)" not in sidebar_css:
            errors.append("装饰皮肤侧栏缺少仅右侧的细分隔线")
        if "inset 0 1px" in sidebar_css or "0 1px 0 rgba(255, 255, 255" in sidebar_css:
            errors.append("装饰皮肤侧栏不应再叠加顶部 inset 高光，否则顶部会出现浅色细线")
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
    avatar = FE / "src/assets/images/profile.jpg"
    if not avatar.is_file() or avatar.stat().st_size < 10_000:
        errors.append("缺少默认头像 profile.jpg 或体积异常（应为优化后的有效图片）")
    else:
        for ref in ("src/store/modules/user.ts", "src/views/lock.vue", "src/views/system/user/view.vue"):
            if "assets/images/profile.jpg" not in read(ref):
                errors.append(f"{ref} 未使用统一默认头像 profile.jpg")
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


    # —— 默认设计规则：全站时间列/人员列可排序、人员按拼音、展示为昵称+工号 ——
    sort_target_terms = ("时间", "日期", "人员", "创建者", "创建人", "申请人", "受理人", "操作人", "登录人", "昵称", "工号")
    sortable_files: list[str] = []
    for vue in sorted((FE / "src/views").rglob("*.vue")):
        source = vue.read_text(encoding="utf-8")
        rel = vue.relative_to(FE).as_posix()
        for tag in re.findall(r"<el-table-column\b([^>]*)>", source, re.S):
            label = re.search(r'(?<!:)\blabel="([^"]*)"', tag)
            prop = re.search(r'(?<!:)\bprop="([^"]*)"', tag)
            label_text = label.group(1) if label else ""
            if not any(term in label_text for term in sort_target_terms):
                continue
            if not re.search(r'\bsortable="custom"', tag) and 'sortable="custom"' not in tag:
                errors.append(f"时间/人员列缺少自定义排序：{rel} · {label_text}（prop={prop.group(1) if prop else '?'}）")
        custom_sort = re.findall(r"<el-table\b([^>]*)>", source, re.S)
        if any('sortable="custom"' in tag for tag in re.findall(r"<el-table-column\b([^>]*)>", source, re.S)):
            sortable_files.append(rel)
            if not any('@sort-change="handleSortChange"' in tag for tag in custom_sort):
                errors.append(f"存在可排序列但 el-table 未绑定 @sort-change=\"handleSortChange\"：{rel}")
            uses_shared = re.search(r"""from\s+['"]@/utils/tableSort['"]""", source) is not None and "useMousseTableSort(" in source
            # 纯本地数据集（角色授权弹窗）先对全集排序再分页，不走后端查询。
            uses_local_full_set = rel == "src/views/system/user/authRoleDialog.vue" and all(token in source for token in ("sortedRoles", "pagedRoles", "sortOrder.value", "clearSort?.()"))
            if not uses_shared and not uses_local_full_set:
                errors.append(f"排序页未复用 useMousseTableSort 或本地全集排序：{rel}")
            if uses_shared and "resetSort(" not in source:
                errors.append(f"排序页重置操作未调用 resetSort()：{rel}")
    for required in ("src/views/system/user/index.vue", "src/views/system/dept/index.vue", "src/views/system/role/authUser.vue",
                     "src/views/system/user/authRoleDialog.vue", "src/views/system/notice/ReadUsers.vue", "src/views/monitor/online/index.vue",
                     "src/views/monitor/logininfor/index.vue", "src/views/monitor/operlog/index.vue", "src/views/monitor/job/log.vue"):
        if required not in sortable_files:
            errors.append(f"关键列表遗漏时间/人员排序接入：{required}")
    if (FE / "src/views/demo/ticket/index.vue").is_file() and "src/views/demo/ticket/index.vue" not in sortable_files:
        errors.append("示例工单列表遗漏时间/人员排序接入")
    table_sort = read("src/utils/tableSort.ts")
    for token in ("query.orderByColumn = prop", "query.isAsc = order === 'ascending' ? 'asc' : 'desc'", "delete query.orderByColumn", "delete query.isAsc", "tableRef.value?.clearSort?.()", "if (clearing) return"):
        if token not in table_sort:
            errors.append(f"useMousseTableSort 缺少排序/清空箭头语义：{token}")
    user_tpl2 = read("src/views/system/user/index.vue")
    for label, prop in (("工号", "employeeId"), ("昵称", "nickName"), ("创建时间", "createTime")):
        if not re.search(rf'<el-table-column\s+label="{label}"[^>]*prop="{prop}"[^>]*sortable="custom"', user_tpl2, re.S):
            errors.append(f"用户主数据应按“{label}”独立成列且可排序（prop={prop}）")
    if 'label="用户账号"' in user_tpl2 or 'label="用户昵称"' in user_tpl2 or 'label="用户名称"' in user_tpl2:
        errors.append("用户主数据表头仍使用旧“账号/用户名称”口径")
    person_ts = read("src/utils/person.ts")
    for token in ("export function formatPersonName", "export function personDisplayName", "if (!nick || nick === workNo)", "return nick + workNo"):
        if token not in person_ts:
            errors.append(f"前端人员展示单一入口缺少约定语义：{token}")
    for rel, tokens in (("src/views/login.vue", ("请输入您的工号",)), ("src/components/UserSelect.vue", ("formatPersonName", "昵称或工号")),
                        ("src/views/index.vue", ("formatPersonName", "userStore.nickName", "userStore.name")),
                        ("src/views/lock.vue", ("formatPersonName", "userStore.nickName", "userStore.name"))):
        target = FE / rel
        if target.is_file() and not all(token in target.read_text(encoding="utf-8") for token in tokens):
            errors.append(f"人员口径未接入：{rel}")
    # 顶栏头像处是明确例外：仅显示昵称，不拼接工号；首页问候等其余位置仍保留昵称+工号。
    navbar_path = FE / "src/layout/components/Navbar.vue"
    if navbar_path.is_file():
        navbar = navbar_path.read_text(encoding="utf-8")
        if "{{ userNickname }}" not in navbar or "const userNickname = computed(() => userStore.nickName?.trim() || '—')" not in navbar:
            errors.append("顶部导航栏头像处应仅绑定昵称，昵称为空时显示占位符")
        if any(token in navbar for token in ("formatPersonName", "userStore.name", "userDisplayName")):
            errors.append("顶部导航栏不应拼接或显示工号/显示名")

    # 后端排序契约：白名单键必须与各列表前端列 prop 对齐，人员姓名必须走拼音排序。
    common_utils = ROOT / "backend/ruoyi-common/src/main/java/com/ruoyi/common/utils"
    sort_utils_path = common_utils / "MousseSortUtils.java"
    sort_utils = sort_utils_path.read_text(encoding="utf-8") if sort_utils_path.is_file() else ""
    for token in ("utf8mb4_zh_0900_as_cs", "PageHelper.startPage(", "page.setUnsafeOrderBy(orderBy)", "whitelist.get(column)", '"desc".equalsIgnoreCase(direction)'):
        if token not in sort_utils:
            errors.append(f"MousseSortUtils 缺少白名单/中文排序关键语义：{token}")
    person_utils_path = common_utils / "PersonNameUtils.java"
    person_utils = person_utils_path.read_text(encoding="utf-8") if person_utils_path.is_file() else ""
    for token in ("public static String display(String nickname, String workNo)", "nick.equals(account)", "return nick + account"):
        if token not in person_utils:
            errors.append(f"PersonNameUtils 缺少昵称+工号约定语义：{token}")
    if not all((ROOT / f).is_file() for f in ("backend/ruoyi-common/src/test/java/com/ruoyi/common/utils/MousseSortUtilsTest.java", "backend/ruoyi-common/src/test/java/com/ruoyi/common/utils/PersonNameUtilsTest.java")):
        errors.append("公共排序/人员展示工具缺少单元测试")
    user_entity = (ROOT / "backend/ruoyi-common/src/main/java/com/ruoyi/common/core/domain/entity/SysUser.java").read_text(encoding="utf-8")
    for token in ("private String employeeId;", "public String getEmployeeId()", "public void setEmployeeId(String employeeId)"):
        if token not in user_entity:
            errors.append(f"SysUser 工号属性未统一为 employeeId：缺少 {token}")
    if "private String userName;" in user_entity or "getUserName(" in user_entity:
        errors.append("SysUser 仍残留旧工号属性 userName")
    for rel in ("backend/ruoyi-system/src/main/resources/mapper/system/SysUserMapper.xml", "backend/ruoyi-system/src/main/resources/mapper/system/SysLogininforMapper.xml", "backend/ruoyi-system/src/main/resources/mapper/system/SysNoticeReadMapper.xml", "backend/ruoyi-demo/src/main/resources/mapper/demo/DemoTicketMapper.xml", "backend/ruoyi-quartz/src/main/resources/mapper/quartz/SysJobMapper.xml"):
        path = ROOT / rel
        if path.is_file() and "user_name" in path.read_text(encoding="utf-8"):
            errors.append(f"Mapper 仍引用旧列 user_name：{rel}")
    sql_file = ROOT / "backend/sql/ry_20260417.sql"
    sql_base = sql_file.read_text(encoding="utf-8")
    if not re.search(r"employee_id\s+varchar\(30\)\s+not null\s+comment '工号'", sql_base) or not re.search(r"employee_id\s+varchar\(50\)\s+default ''\s+comment '工号'", sql_base):
        errors.append("基线 sys_user / sys_logininfor 的工号列应统一命名为 employee_id")
    if re.search(r"\buser_name\b", sql_base):
        errors.append("基线 SQL 仍残留旧列名 user_name")
    backend_roots = ("backend/ruoyi-admin/src/main/java/com/ruoyi/web/controller", "backend/ruoyi-demo/src/main/java/com/ruoyi/demo/controller", "backend/ruoyi-quartz/src/main/java/com/ruoyi/quartz/controller")
    def controller_source(suffix: str) -> str:
        for base in backend_roots:
            for candidate in (ROOT / base).rglob(suffix):
                return candidate.read_text(encoding="utf-8")
        return ""
    whitelist_contract = {
        "SysUserController.java": ('"employeeId", "u.employee_id"', '"nickName", MousseSortUtils.pinyin("u.nick_name")', '"createTime", "u.create_time"'),
        "SysRoleController.java": ('"createTime", "r.create_time"', '"employeeId", "u.employee_id"', '"nickName", MousseSortUtils.pinyin("u.nick_name")', '"createTime", "u.create_time"'),
        "SysNoticeController.java": ('"createByName", MousseSortUtils.pinyin("create_by_name")', '"createTime", "create_time"', '"employeeId", "u.employee_id"', '"readTime", "r.read_time"'),
        "SysOperlogController.java": ('"operByName", MousseSortUtils.pinyin("oper_by_name")', '"operTime", "oper_time"', '"costTime", "cost_time"'),
        "SysLogininforController.java": ('"userDisplayName", MousseSortUtils.pinyin("user_display_name")', '"loginTime", "login_time"'),
        "DemoTicketController.java": ('"expectedDate", "t.expected_date"', '"createTime", "t.create_time"', '"applicantName", MousseSortUtils.pinyin(', '"handlerName", MousseSortUtils.pinyin('),
        "SysConfigController.java": ('"createTime", "create_time"',), "SysDictTypeController.java": ('"createTime", "create_time"',),
        "SysDictDataController.java": ('"createTime", "create_time"',), "SysPostController.java": ('"createTime", "create_time"',), "SysJobLogController.java": ('"createTime", "create_time"',),
        "SysJobController.java": ('"createTime", "create_time"', '"createByName", MousseSortUtils.pinyin("create_by_name")'),
    }
    for controller, tokens in whitelist_contract.items():
        source = controller_source(controller)
        if controller == "DemoTicketController.java" and not source:
            # 初始化收尾后的新项目已移除示例模块；原生列表排序仍须全部通过。
            continue
        norm = re.sub(r"\s+", " ", source)
        if "MousseSortUtils.startPage(" not in norm:
            errors.append(f"{controller} 未经 MousseSortUtils 白名单分页排序")
        for token in tokens:
            if token not in norm:
                errors.append(f"{controller} 排序白名单缺少/错配：{token}")
        if "PageHelper.startPage(" in norm and "PageHelper.startPage(pageDomain" not in norm:
            errors.append(f"{controller} 仍直接调用 PageHelper.startPage，应改用 MousseSortUtils")
    role_ctrl = re.sub(r"\s+", " ", controller_source("SysRoleController.java"))
    if role_ctrl.count('"nickName", MousseSortUtils.pinyin("u.nick_name")') < 2:
        errors.append("角色成员已分配/未分配两个列表都应支持昵称拼音排序")
    job_ctrl = controller_source("SysJobController.java")
    if "startPage();" in job_ctrl or "PageHelper.startPage(" in job_ctrl:
        errors.append("定时任务列表仍使用原生 startPage() 透传排序列，应改用 MousseSortUtils 白名单")
    # 人员展示 SQL 派生口径必须与 PersonNameUtils 一致：trim、缺项回退、昵称与工号相同不重复拼接。
    for rel in ("backend/ruoyi-demo/src/main/resources/mapper/demo/DemoTicketMapper.xml",
                "backend/ruoyi-demo/src/main/resources/mapper/demo/DemoTicketLogMapper.xml",
                "backend/ruoyi-system/src/main/resources/mapper/system/SysNoticeMapper.xml",
                "backend/ruoyi-system/src/main/resources/mapper/system/SysLogininforMapper.xml",
                "backend/ruoyi-system/src/main/resources/mapper/system/SysOperLogMapper.xml",
                "backend/ruoyi-system/src/main/resources/mapper/system/SysUserMapper.xml",
                "backend/ruoyi-quartz/src/main/resources/mapper/quartz/SysJobMapper.xml"):
        mapper_path = ROOT / rel
        if not mapper_path.is_file():
            # 初始化收尾后的新项目已移除示例模块（DemoTicketMapper/DemoTicketLogMapper）
            continue
        mapper_text = mapper_path.read_text(encoding="utf-8-sig")
        if "concat(ifnull(" in mapper_text:
            errors.append(f"SQL 人员展示派生名仍用未去重/未 trim 的 concat(ifnull(...))：{rel}")
        if "trim(ifnull(" not in mapper_text or "then trim(ifnull(" not in mapper_text:
            errors.append(f"SQL 人员展示派生名缺少去空白与相等去重分支：{rel}")
    # 公告未读数必须按全部正常公告统计，不能从限量列表推导；已读记录只允许写入存在且正常的公告。
    notice_ctrl_src = controller_source("SysNoticeController.java")
    if "noticeReadService.selectUnreadCount(userId)" not in notice_ctrl_src or "filter(n -> !n.getIsRead()).count()" in notice_ctrl_src:
        errors.append("顶栏公告未读数应按正常公告总数与当前用户已读记录计算，不能只统计限量返回的列表")
    notice_read_mapper = (ROOT / "backend/ruoyi-system/src/main/resources/mapper/system/SysNoticeReadMapper.xml").read_text(encoding="utf-8-sig")
    if notice_read_mapper.count("from sys_notice n") < 3 or notice_read_mapper.count("n.status = '0'") < 3:
        errors.append("公告已读写入与未读统计均应限定存在且状态正常的公告")
    notice_js = read("src/layout/components/HeaderNotice/index.vue")
    if "unreadCount.value = 0" in notice_js or "unreadCount.value > 0)" in notice_js:
        errors.append("公告铃铛不应把列表内全部已读等同于全部公告已读，也不能用总未读数判断「全部已读」是否可点")
    # 业务取值校验只接受启用字典项，停用值不得继续创建或编辑。
    dict_mapper = (ROOT / "backend/ruoyi-system/src/main/resources/mapper/system/SysDictDataMapper.xml").read_text(encoding="utf-8-sig")
    if not re.search(r'id="selectDictLabel"[\s\S]*?and status = \'0\'', dict_mapper):
        errors.append("selectDictLabel 应只匹配启用状态（status='0'）的字典项")
    dept_ctrl = controller_source("SysDeptController.java")
    for token in ('"createTime".equals(pageDomain.getOrderByColumn())', "Comparator.nullsLast(dateOrder)", "thenComparing(SysDept::getDeptId"):
        if token not in dept_ctrl:
            errors.append(f"部门树未按 createTime 对平铺结果稳定排序：{token}")
    online_ctrl = controller_source("SysUserOnlineController.java")
    for token in ('"displayName".equals(column)', "Collator.getInstance(Locale.CHINA)", '"loginTime".equals(column)', "Comparator.nullsLast(Comparator.naturalOrder())"):
        if token not in online_ctrl:
            errors.append(f"在线会话排序缺少中文 Collator/时间白名单语义：{token}")
    # 用户可见更新说明与操作指南不再残留旧口味名、旧管理员称呼或已撤回的“花纹”描述。
    visible_docs = [("发布说明", releases)]
    if (FE / "src/views/guide/content.ts").is_file():
        visible_docs.append(("操作指南", read("src/views/guide/content.ts")))
    for rel, body in visible_docs:
        for stale in ("慕斯管理员", "香草奶油", "抹茶", "莓果", "海盐", "原味皮肤", "同花纹", "默认管理员账号为 mousse"):
            if stale in body:
                errors.append(f"{rel}仍残留旧口径：{stale}")
    if "昵称+工号" not in releases or "排序" not in releases or "B0001" not in releases or "自动分配" not in releases:
        errors.append("用户发布说明需写明内置管理员工号 B0001、后续工号自动分配、昵称+工号展示与统一排序")
    guide_content = read("src/views/guide/content.ts") if (FE / "src/views/guide/content.ts").is_file() else ""
    if not guide_content:
        errors.append("缺少操作指南内容 content.ts；初始化收尾应保留通用操作指南")
    elif "demoGuideChapters" in guide_content:
        # 带示例工单章节的完整指南只应存在于仍包含示例模块与内置示例人员的仓库。
        if "B0005" not in releases or "B0002" not in releases or "B0004" not in releases:
            errors.append("含示例章节的发布说明需写明 B0001–B0004 内置人员及后续从 B0005 自动分配")
        if not (FE / "src/views/guide/demo.ts").is_file():
            errors.append("操作指南引用了 demoGuideChapters，但缺少独立的示例章节 demo.ts")
    else:
        if any(token in guide_content for token in ("示例工单", "示例角色", "'demo'", "B0002")):
            errors.append("初始化收尾后的操作指南应保留通用章节并移除示例工单章节")
        if not all(token in guide_content for token in ("一、使用前须知", "二、外观与主题", "三、首页与快捷入口", "四、系统管理", "五、个人中心与常见问题")):
            errors.append("操作指南通用章节不完整或移除示例模块后章号未顺延")
    if guide_content and "默认不会弹出修改密码提示" not in guide_content:
        errors.append("操作指南应说明默认不弹出初始密码修改提示")
    # 新增用户默认工号：界面留空自动生成；后端在事务内用序列表行锁分配 B 系列顺序号，编辑不可清空。
    if 'placeholder="留空自动生成（B0001 起顺序递增）"' not in user_tpl2 or 'employeeId: [{ required: true' in user_tpl2:
        errors.append("新增用户表单应允许工号留空并提示 B 系列自动生成，不再强制手输")
    emp_utils = ROOT / "backend/ruoyi-common/src/main/java/com/ruoyi/common/utils/EmployeeIdUtils.java"
    emp_utils_src = emp_utils.read_text(encoding="utf-8") if emp_utils.is_file() else ""
    for token in ('public static final String PREFIX = "B"', "MIN_DIGITS = 4", 'Pattern.compile("^B([0-9]{4,})$")', "sequence <= 0"):
        if token not in emp_utils_src:
            errors.append(f"默认工号工具缺少 B 系列四位/递增格式契约：{token}")
    if not (ROOT / "backend/ruoyi-common/src/test/java/com/ruoyi/common/utils/EmployeeIdUtilsTest.java").is_file():
        errors.append("默认工号格式/解析工具缺少单元测试")
    user_mapper_src = (ROOT / "backend/ruoyi-system/src/main/java/com/ruoyi/system/mapper/SysUserMapper.java").read_text(encoding="utf-8")
    user_service_src = (ROOT / "backend/ruoyi-system/src/main/java/com/ruoyi/system/service/impl/SysUserServiceImpl.java").read_text(encoding="utf-8")
    for token in ("sys_employee_sequence", "for update", "incrementEmployeeIdSequence", "raiseEmployeeIdSequence", "countEmployeeId"):
        if token not in user_mapper_src:
            errors.append(f"工号序列 Mapper 缺少事务分配/推进语义：{token}")
    for token in ("userMapper.selectEmployeeIdNextValue()", "userMapper.incrementEmployeeIdSequence()", "userMapper.countEmployeeId(candidate)", "userMapper.raiseEmployeeIdSequence(sequence + 1)", "if (StringUtils.isEmpty(providedEmployeeId))"):
        if token not in user_service_src:
            errors.append(f"新增用户服务缺少默认工号事务分配/显式推进逻辑：{token}")
    if "if (StringUtils.isEmpty(user.getEmployeeId()))" not in (ROOT / "backend/ruoyi-admin/src/main/java/com/ruoyi/web/controller/system/SysUserController.java").read_text(encoding="utf-8"):
        errors.append("修改用户接口应拒绝清空已有工号")

    for item in errors:
        print(f"[frontend] {item}", file=sys.stderr)
    if errors:
        return 1
    print(f"[frontend] 皮肤 {len(found)} 套、主色 {len(primaries)} 个、加载/空态、列表布局、用户科室、{len(sortable_files)} 个页面的时间/人员排序与工号口径静态契约通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
