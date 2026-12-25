/**
 * 全站 v-loading 的慕斯漩涡实现：在 Element Plus 默认指令前写入自定义 SVG。
 * 必须在 app.use(ElementPlus) 之后注册，才能覆盖默认 loading 指令。
 */
import type { DirectiveBinding, ObjectDirective } from 'vue'
import { ElLoading } from 'element-plus'
import { MOUSSE_LOADING_SVG, MOUSSE_LOADING_VIEW_BOX } from '@/config/loading'

/** Element Plus 自带 v-loading 指令，保留其显示延迟、遮罩与区域加载逻辑。 */
const base = (ElLoading as unknown as { directive: any }).directive

function applyLoadingAttrs(el: HTMLElement) {
  el.setAttribute('element-loading-svg', MOUSSE_LOADING_SVG)
  el.setAttribute('element-loading-svg-view-box', MOUSSE_LOADING_VIEW_BOX)
}

export const mousseLoading: ObjectDirective<HTMLElement> = {
  mounted(el: HTMLElement, binding: DirectiveBinding) {
    applyLoadingAttrs(el)
    base.mounted?.(el, binding)
  },
  updated(el: HTMLElement, binding: DirectiveBinding) {
    applyLoadingAttrs(el)
    base.updated?.(el, binding)
  },
  unmounted(el: HTMLElement) {
    base.unmounted?.(el)
  }
}

export default mousseLoading
