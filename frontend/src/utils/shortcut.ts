import { getNormalPath } from '@/utils/ruoyi'

/** 快捷入口上限 */
export const SHORTCUT_MAX = 12

/** 自定义名称长度上限 */
export const SHORTCUT_NAME_MAX = 20

/** 首页自身不作为快捷入口候选 */
const EXCLUDED_PATHS = ['/index']

/** 未配置时按顺序尝试推荐的默认入口，最终仍以当前用户真实可访问的菜单为准 */
export const DEFAULT_SHORTCUT_PATHS = ['/demo/ticket', '/system/user', '/system/role', '/system/menu']

/** 可作为快捷入口的候选（来自可见路由树的叶子菜单） */
export interface ShortcutOption {
  /** 完整路由 path，已归一化 */
  path: string
  /** 菜单标题（meta.title） */
  title: string
  /** 菜单图标（meta.icon），为空则不画图标 */
  icon: string
}

/** 持久化的一条入口；name 为空表示使用菜单标题 */
export interface ShortcutEntry {
  path: string
  name?: string | null
}

/** 要渲染的一枚入口：候选信息 + 本人自定义后的显示名 */
export interface ShortcutDisplay {
  path: string
  /** 最终显示名 = name 非空时取 name，否则取菜单标题 */
  title: string
  /** 菜单原标题，不随改名变化 */
  menuTitle: string
  icon: string
  /** 本人自定义的名字；空串表示用菜单原名 */
  name: string
}

interface RouteLike {
  path?: string
  hidden?: boolean
  redirect?: string
  meta?: {
    title?: string
    icon?: string
  }
  children?: RouteLike[]
}

/**
 * 递归收集候选入口，与顶部菜单搜索同源（permissionStore.defaultRoutes）。
 * 有 children 的只递归、父级目录本身不产出；hidden 整棵跳过；叶子必须带 meta.title。
 */
export function collectShortcutOptions(routes: RouteLike[]): ShortcutOption[] {
  const out: ShortcutOption[] = []
  walk(routes || [], '', false, out)
  return out
}

function walk(list: RouteLike[], basePath: string, hiddenAncestor: boolean, out: ShortcutOption[]): void {
  for (const route of list) {
    if (!route) continue
    const fullPath = getNormalPath(basePath + '/' + (route.path || ''))
    const hidden = hiddenAncestor || route.hidden === true
    const children = route.children || []
    if (children.length > 0) {
      walk(children, fullPath, hidden, out)
      continue
    }
    if (hidden || route.redirect === 'noRedirect' || !route.meta || !route.meta.title) continue
    if (EXCLUDED_PATHS.indexOf(fullPath) >= 0 || out.some((o) => o.path === fullPath)) continue
    out.push({ path: fullPath, title: route.meta.title, icon: route.meta.icon || '' })
  }
}

/** 没有任何已保存配置时使用的默认入口（按当前用户可见的候选过滤） */
export function defaultShortcutItems(options: ShortcutOption[]): ShortcutDisplay[] {
  const map = new Map(options.map((o) => [o.path, o]))
  const out: ShortcutDisplay[] = []
  for (const path of DEFAULT_SHORTCUT_PATHS) {
    const opt = map.get(path)
    if (!opt) continue
    out.push({ path: opt.path, title: opt.title, menuTitle: opt.title, icon: opt.icon, name: '' })
  }
  return out
}

/**
 * 把保存的条目解析为最终要渲染的入口列表。
 * saved 为 null 表示从未配置（回落到默认入口）；空数组表示主动配成空，不回退默认。
 * 候选池里不存在的 path 静默丢弃，不回写存储。
 */
export function resolveShortcutItems(saved: ShortcutEntry[] | null, options: ShortcutOption[]): ShortcutDisplay[] {
  if (saved === null) return defaultShortcutItems(options)
  const map = new Map(options.map((o) => [o.path, o]))
  const out: ShortcutDisplay[] = []
  for (const entry of saved) {
    const opt = entry && entry.path ? map.get(entry.path) : undefined
    if (!opt || out.some((o) => o.path === opt.path)) continue
    const name = (entry.name || '').trim()
    out.push({ path: opt.path, title: name || opt.title, menuTitle: opt.title, icon: opt.icon, name })
    if (out.length >= SHORTCUT_MAX) break
  }
  return out
}

/** 提交 / 保存的唯一出口：空名字归一为 null（继续使用菜单原名） */
export function toShortcutPayload(selected: ShortcutDisplay[]): ShortcutEntry[] {
  return selected.map((s) => ({ path: s.path, name: s.name.trim() || null }))
}

/* ---------------- 本机存储（按当前登录用户的主键隔离） ---------------- */

export function shortcutStorageKey(userKey: string | number): string {
  return `ms-shortcut:${String(userKey || 'guest')}`
}

function isEntry(value: unknown): value is ShortcutEntry {
  if (!value || typeof value !== 'object') return false
  const entry = value as Record<string, unknown>
  return typeof entry.path === 'string' && entry.path.length > 0 && (entry.name === undefined || entry.name === null || typeof entry.name === 'string')
}

/** 读取本用户保存的快捷入口；没有保存或内容损坏时返回 null（使用默认入口） */
export function readStoredShortcut(key: string): ShortcutEntry[] | null {
  try {
    const raw = localStorage.getItem(key)
    if (raw === null) return null
    const parsed: unknown = JSON.parse(raw)
    if (!Array.isArray(parsed)) return null
    return parsed.filter(isEntry).slice(0, SHORTCUT_MAX).map((e) => ({ path: e.path, name: (e.name || '').trim().slice(0, SHORTCUT_NAME_MAX) || null }))
  } catch {
    return null
  }
}

/** 保存本用户的快捷入口；存储不可用时返回 false，由调用方提示 */
export function writeStoredShortcut(key: string, items: ShortcutEntry[]): boolean {
  try {
    localStorage.setItem(key, JSON.stringify(items))
    return true
  } catch {
    return false
  }
}

/** 恢复默认：清除本用户的保存记录，回到未配置状态 */
export function clearStoredShortcut(key: string): void {
  try {
    localStorage.removeItem(key)
  } catch {
    /* 存储不可用时没有可清除的记录 */
  }
}
