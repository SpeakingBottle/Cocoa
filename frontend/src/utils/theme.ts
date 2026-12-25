import { getSkin } from '@/config/skins'

/**
 * 暗色模式下 primary 浅色系列的混合基色。
 *
 * ⚠️ 与 Element Plus 暗色 css-vars 同口径：EP 暗色 `--el-color-primary-light-9`
 * = mix(primary, #141414, 90%)（实测 #409eff → rgb(24,34,43)）。
 * **必须按当前主题换基色**：getLightColor 是「向白混合」，暗色下 light-9 会得到近白色
 * （#ecf5ff 量级）；而这里的变量是**内联写在 `<html>` 上**的，优先级高于 EP 的
 * element-plus/theme-chalk/dark/css-vars.css，于是暗色下所有 `var(--el-color-primary-light-*)`
 * 背景都变成近白底、撞上暗色的 `--el-text-color-primary: #ffffff` → 白底白字
 * （「流程配置」选中节点、标签栏激活页签、移动端卡片等一律中招）。
 */
const DARK_LIGHT_MIX_BASE = '#141414'

/**
 * 暗色下皮肤主色的文本提亮比例（向白混合）。
 *
 * 皮肤主色是为浅色底挑的深色（白底对比 4.8~5.4:1），暗色下若继续按 `softenPrimaryForDark`
 * 往暗处混，文本只剩 2.3~2.7:1，远低于 WCAG AA 的 4.5:1。向白混 30% 后文本回到 5.5~6.0:1；
 * 而「白字压在主色填充上」的场景（主按钮、分页当前页、勾选控件）需要深色底，改由
 * `--ms-color-primary-fill` 单独承载，避免提亮后白字反而看不清。
 */
const DARK_TEXT_WHITE_MIX = 0.3

// 处理主题样式
export function handleThemeStyle(theme: string): void {
  const root = document.documentElement
  const isDark = typeof document !== 'undefined' && root.classList.contains('dark')
  // 「是不是装饰皮肤」只在皮肤表里判一次（`SkinDef.decorated`），这里不另写一份 `!== 'default'`：
  // 默认皮肤保持系统原样，暗色下仍只做柔化，不拆文本 / 填充两组令牌
  const { decorated } = getSkin(root.dataset.skin)
  const primary = isDark
    ? decorated
      ? mixHexColors(theme, '#ffffff', DARK_TEXT_WHITE_MIX)
      : softenPrimaryForDark(theme)
    : theme
  // 填充色：白字压在上面的场景用它；浅色档与主色相同
  const fill = isDark ? softenPrimaryForDark(theme) : theme

  root.style.setProperty('--el-color-primary', primary)
  root.style.setProperty('--ms-color-primary-fill', fill)
  root.style.setProperty('--ms-color-primary-fill-hover', mixHexColors(fill, '#ffffff', 0.12))
  root.style.setProperty('--ms-color-primary-fill-active', mixHexColors(fill, '#000000', 0.12))

  for (let i = 1; i <= 9; i++) {
    // 亮色：向白混合；暗色：向 DARK_LIGHT_MIX_BASE 混合（同 EP 暗色口径），否则暗色下是白底
    const light = isDark
      ? mixHexColors(primary, DARK_LIGHT_MIX_BASE, i / 10)
      : getLightColor(primary, i / 10)
    root.style.setProperty(`--el-color-primary-light-${i}`, light)
  }
  for (let i = 1; i <= 9; i++) {
    root.style.setProperty(`--el-color-primary-dark-${i}`, `${getDarkColor(primary, i / 10)}`)
  }
}

/** 混合两种十六进制颜色 */
export function mixHexColors(fg: string, bg: string, t: number): string {
  const a = hexToRgb(String(fg).replace('#', ''))
  const b = hexToRgb(String(bg).replace('#', ''))
  const out = [0, 1, 2].map((i) => Math.round(a[i] * (1 - t) + b[i] * t))
  return rgbToHex(out[0], out[1], out[2])
}

/** 暗色模式下柔化主题色 */
export function softenPrimaryForDark(theme: string): string {
  return mixHexColors(theme, '#2d3036', 0.34)
}

// hex颜色转rgb颜色
export function hexToRgb(str: string): number[] {
  str = str.replace('#', '')
  const hexs = str.match(/../g) || []
  for (let i = 0; i < 3; i++) {
    hexs[i] = String(parseInt(hexs[i], 16))
  }
  return hexs.map(h => parseInt(h))
}

// rgb颜色转Hex颜色
export function rgbToHex(r: number, g: number, b: number): string {
  const hexs = [r.toString(16), g.toString(16), b.toString(16)]
  for (let i = 0; i < 3; i++) {
    if (hexs[i].length == 1) {
      hexs[i] = `0${hexs[i]}`
    }
  }
  return `#${hexs.join('')}`
}

// 变浅颜色值
export function getLightColor(color: string, level: number): string {
  const rgb = hexToRgb(color)
  for (let i = 0; i < 3; i++) {
    rgb[i] = Math.floor((255 - rgb[i]) * level + rgb[i])
  }
  return rgbToHex(rgb[0], rgb[1], rgb[2])
}

// 变深颜色值
export function getDarkColor(color: string, level: number): string {
  const rgb = hexToRgb(color)
  for (let i = 0; i < 3; i++) {
    rgb[i] = Math.floor(rgb[i] * (1 - level))
  }
  return rgbToHex(rgb[0], rgb[1], rgb[2])
}
