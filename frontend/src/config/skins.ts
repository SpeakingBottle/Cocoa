/**
 * 慕斯主题皮肤定义（单一来源）。
 *
 * 皮肤 = 主色 + 整页柔和背景 + 深色毛玻璃侧栏 + 浮起卡片投影。
 * 明暗不是两套皮肤：同名皮肤按 `html.dark` 换用同一母题的暗色背景。
 * 背景只画大面积低对比渐变、柔焦色场或丝缎光带，不画具体物件；
 * 登录 / 注册与主界面共用同一份 `background` / `backgroundDark`。
 * 默认原味皮肤不铺底图，沿用 Element Plus 原生蓝与系统卡片外观。
 * 主色统一由 `handleThemeStyle` 写入，暗色下会重算 light-* 系列并提亮文本主色。
 */
import logo from '@/assets/logo/logo.svg'
import vanillaMark from '@/assets/logo/vanilla.svg'
import matchaMark from '@/assets/logo/matcha.svg'
import berryMark from '@/assets/logo/berry.svg'
import seaSaltMark from '@/assets/logo/sea-salt.svg'
import artVanillaLight from '@/assets/images/skins/vanilla-light.svg'
import artVanillaDark from '@/assets/images/skins/vanilla-dark.svg'
import artMatchaLight from '@/assets/images/skins/matcha-light.svg'
import artMatchaDark from '@/assets/images/skins/matcha-dark.svg'
import artBerryLight from '@/assets/images/skins/berry-light.svg'
import artBerryDark from '@/assets/images/skins/berry-dark.svg'
import artSeaSaltLight from '@/assets/images/skins/sea-salt-light.svg'
import artSeaSaltDark from '@/assets/images/skins/sea-salt-dark.svg'

export type SkinKey = 'default' | 'vanilla' | 'matcha' | 'berry' | 'sea-salt'

export interface SkinDef {
  key: SkinKey
  /** 面板显示名 */
  name: string
  /** 内部说明，仅用于开发文档与无障碍描述 */
  desc: string
  /** Element Plus 主色；暗色模式由 handleThemeStyle 统一换算 */
  primary: string
  /** 系统标识（侧栏左上角 / 浏览器标签页 / 登录页）：同一块圆角底板，内芯随皮肤。 */
  mark: string
  /** 亮色档整页背景；原味为 none */
  background: string
  /** 暗色档整页背景；原味为 none */
  backgroundDark: string
  /** 面板缩略图的亮色底图 */
  thumb: string
  /** 面板缩略图的暗色底图 */
  thumbDark: string
  /** 深色侧栏毛玻璃叠层（亮色档 / 暗色档） */
  sidebarOverlayLight: string
  sidebarOverlayDark: string
  /** 窄窗口降级为同色系渐变，避免大幅纹理干扰阅读 */
  mobileBackground: string
  mobileBackgroundDark: string
  /** 是否启用整页背景与浮起卡片 */
  decorated: boolean
}

export const SKINS: SkinDef[] = [
  {
    key: 'default',
    name: '原味',
    desc: '不铺背景，沿用 Element Plus 原生蓝与系统卡片外观',
    primary: '#409EFF',
    mark: logo,
    background: 'none',
    backgroundDark: 'none',
    thumb: 'linear-gradient(180deg, #f7f9fc 0%, #eef1f6 100%)',
    thumbDark: 'linear-gradient(180deg, #23262d 0%, #16181c 100%)',
    sidebarOverlayLight: 'linear-gradient(180deg, #304156, #263445)',
    sidebarOverlayDark: 'linear-gradient(180deg, #304156, #263445)',
    mobileBackground: 'none',
    mobileBackgroundDark: 'none',
    decorated: false
  },
  {
    key: 'vanilla',
    name: '香草奶油',
    desc: '奶油白底上的暖光与柔焦丝缎褶皱，焦糖暖色调',
    primary: '#A65F32',
    mark: vanillaMark,
    background: `url("${artVanillaLight}")`,
    backgroundDark: `url("${artVanillaDark}")`,
    thumb: `url("${artVanillaLight}")`,
    thumbDark: `url("${artVanillaDark}")`,
    sidebarOverlayLight: 'linear-gradient(180deg, rgba(58,38,27,.82), rgba(45,29,21,.90))',
    sidebarOverlayDark: 'linear-gradient(180deg, rgba(46,31,24,.93), rgba(33,23,18,.96))',
    mobileBackground: 'linear-gradient(160deg, #f9ead9 0%, #fff6ec 100%)',
    mobileBackgroundDark: 'linear-gradient(160deg, #211712 0%, #30211a 100%)',
    decorated: true
  },
  {
    key: 'matcha',
    name: '抹茶',
    desc: '浅抹茶绿底上的柔焦色场与极淡山脊线，留白克制',
    primary: '#467A55',
    mark: matchaMark,
    background: `url("${artMatchaLight}")`,
    backgroundDark: `url("${artMatchaDark}")`,
    thumb: `url("${artMatchaLight}")`,
    thumbDark: `url("${artMatchaDark}")`,
    sidebarOverlayLight: 'linear-gradient(180deg, rgba(22,48,36,.83), rgba(17,38,29,.90))',
    sidebarOverlayDark: 'linear-gradient(180deg, rgba(15,36,27,.93), rgba(10,26,20,.96))',
    mobileBackground: 'linear-gradient(160deg, #dcebd8 0%, #f1f7ec 100%)',
    mobileBackgroundDark: 'linear-gradient(160deg, #0d1a14 0%, #15251c 100%)',
    decorated: true
  },
  {
    key: 'berry',
    name: '莓果',
    desc: '淡莓粉白底上的丝缎褶皱与玫粉柔光，温柔通透',
    primary: '#B04E78',
    mark: berryMark,
    background: `url("${artBerryLight}")`,
    backgroundDark: `url("${artBerryDark}")`,
    thumb: `url("${artBerryLight}")`,
    thumbDark: `url("${artBerryDark}")`,
    sidebarOverlayLight: 'linear-gradient(180deg, rgba(64,25,46,.83), rgba(47,18,34,.91))',
    sidebarOverlayDark: 'linear-gradient(180deg, rgba(48,18,35,.93), rgba(34,12,25,.96))',
    mobileBackground: 'linear-gradient(160deg, #f6dfE8 0%, #fff3f7 100%)',
    mobileBackgroundDark: 'linear-gradient(160deg, #1c0e16 0%, #2b1420 100%)',
    decorated: true
  },
  {
    key: 'sea-salt',
    name: '海盐',
    desc: '海盐蓝白底上的斜向柔焦冷光束，清透干净',
    primary: '#3275A3',
    mark: seaSaltMark,
    background: `url("${artSeaSaltLight}")`,
    backgroundDark: `url("${artSeaSaltDark}")`,
    thumb: `url("${artSeaSaltLight}")`,
    thumbDark: `url("${artSeaSaltDark}")`,
    sidebarOverlayLight: 'linear-gradient(180deg, rgba(18,46,68,.83), rgba(13,35,53,.91))',
    sidebarOverlayDark: 'linear-gradient(180deg, rgba(12,34,52,.93), rgba(8,24,38,.96))',
    mobileBackground: 'linear-gradient(160deg, #d9eaf5 0%, #f0f8fc 100%)',
    mobileBackgroundDark: 'linear-gradient(160deg, #0a1723 0%, #102536 100%)',
    decorated: true
  }
]

export const DEFAULT_SKIN_KEY: SkinKey = 'default'
export const SKIN_STORAGE_KEY = 'ms-skin'

const SKIN_MAP = new Map<string, SkinDef>(SKINS.map((skin) => [skin.key, skin]))

/** 按 key 取皮肤定义；未知 key（含旧缓存）一律回落默认皮肤。 */
export function getSkin(key: string | null | undefined): SkinDef {
  return (key && SKIN_MAP.get(key)) || SKIN_MAP.get(DEFAULT_SKIN_KEY)!
}

/** 读本机保存的皮肤；隐私模式或禁用存储时回落默认。 */
export function readStoredSkin(): SkinKey {
  try {
    return getSkin(localStorage.getItem(SKIN_STORAGE_KEY)).key
  } catch {
    return DEFAULT_SKIN_KEY
  }
}

/** 保存到本机（按浏览器，不跨设备）；写失败不阻断切换。 */
export function storeSkin(key: SkinKey): void {
  try {
    localStorage.setItem(SKIN_STORAGE_KEY, key)
  } catch {
    /* 隐私模式下存储不可用，本次切换仍生效 */
  }
}

/**
 * 把皮肤写到 `<html>` 的 data-skin 与 CSS 变量上，只负责样式，不改主色。
 * 亮暗艺术图由 skin.scss 的 html.dark 选择器切换，系统主题变化时无需重跑 JS。
 */
export function applySkin(key: string | null | undefined): SkinDef {
  const def = getSkin(key)
  const root = document.documentElement
  root.dataset.skin = def.key
  root.style.setProperty('--ms-skin-background', def.background)
  root.style.setProperty('--ms-skin-background-dark', def.backgroundDark)
  root.style.setProperty('--ms-skin-sidebar-overlay-light', def.sidebarOverlayLight)
  root.style.setProperty('--ms-skin-sidebar-overlay-dark', def.sidebarOverlayDark)
  root.style.setProperty('--ms-skin-mobile-background', def.mobileBackground)
  root.style.setProperty('--ms-skin-mobile-background-dark', def.mobileBackgroundDark)
  // 浏览器标签页图标与侧栏标识同源：换肤时一起换（默认皮肤用蓝色 M 标识）。
  // 只在浏览器里执行：单测在纯 Node 下 import 本文件时没有 document。
  if (typeof document !== 'undefined') {
    document.querySelector<HTMLLinkElement>('link[rel="icon"]')?.setAttribute('href', def.mark)
  }
  return def
}
