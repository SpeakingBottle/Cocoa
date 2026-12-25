import { nextTick } from 'vue'
import useSettingsStore, { type ThemeColorMode } from '@/store/modules/settings'

/** 圆形揭示的圆心（视口坐标） */
export interface RevealOrigin {
  x: number
  y: number
}

/**
 * 外观模式切换：跟随系统 / 浅色 / 深色，明暗切换时保留 4.7.0 起的
 * 「从点选处扩散的圆形」View Transition 揭示动画。
 *
 * ⚠️ 跟随系统是「策略」而不是一个具体主题：系统本身可能已经是深色，
 *    没有确定的切换方向，所以 auto 一律直接落地，不做揭示动画。
 * ⚠️ `clip-path` 在 Chromium 走主线程逐帧重绘，页面元素多时可能偶发掉帧——这是浏览器合成层限制，
 *    不是写法问题；若改用默认交叉淡化（只动 opacity）可完全消除，但会失去圆形效果。
 */
export function useThemeMode() {
  const settingsStore = useSettingsStore()

  /** 该模式最终会落到深色还是浅色（auto 取系统当前偏好） */
  function resolveDark(mode: ThemeColorMode): boolean {
    if (mode === 'auto') {
      return window.matchMedia('(prefers-color-scheme: dark)').matches
    }
    return mode === 'dark'
  }

  /**
   * 切换外观模式。
   * @param mode   目标模式
   * @param origin 揭示动画圆心；不传则取视口中心（下拉框场景由调用方按控件位置传入）
   */
  async function setMode(mode: ThemeColorMode, origin?: RevealOrigin): Promise<void> {
    if (settingsStore.colorModePreference === mode) {
      return
    }

    // 模式变了但实际明暗没变（如 auto→dark 而系统本就是深色），不需要动画
    if (mode === 'auto' || resolveDark(mode) === settingsStore.isDark) {
      settingsStore.setColorMode(mode)
      return
    }

    const x = origin?.x ?? window.innerWidth / 2
    const y = origin?.y ?? window.innerHeight / 2
    const wasDark = settingsStore.isDark

    const isReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const isSupported = typeof (document as any).startViewTransition === 'function' && !isReducedMotion

    if (!isSupported) {
      settingsStore.setColorMode(mode)
      return
    }

    // 记「本次是否已切换」：transition.finished 在被下一次切换打断时也会 reject，
    // 此时模式已经切过去，不能再补一次把它切回来
    let applied = false
    try {
      const transition = (document as any).startViewTransition(async () => {
        applied = true
        settingsStore.setColorMode(mode)
        await nextTick()
      })
      await transition.ready

      const endRadius = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y))
      const clipPath = [`circle(0px at ${x}px ${y}px)`, `circle(${endRadius}px at ${x}px ${y}px)`]
      document.documentElement.animate(
        {
          clipPath: !wasDark ? [...clipPath].reverse() : clipPath
        },
        {
          duration: 650,
          easing: 'cubic-bezier(0.4, 0, 0.2, 1)',
          fill: 'forwards',
          pseudoElement: !wasDark ? '::view-transition-old(root)' : '::view-transition-new(root)'
        }
      )
      await transition.finished
    } catch (error) {
      if (!applied) {
        settingsStore.setColorMode(mode)
      } else {
        console.warn('Theme view transition was skipped:', error)
      }
    }
  }

  return { setMode }
}
