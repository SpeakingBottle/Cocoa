/**
 * 全站 v-loading 的慕斯漩涡实现：复用 Element Plus 的遮罩、延迟与区域加载状态，
 * 在其挂载后把默认圆环替换为原创 SVG。
 *
 * 不通过 `element-loading-svg` / `spinner` 选项传入：Element Plus 2.13 会同时给
 * `<svg>` 传 innerHTML 与默认 circle 子节点，Vue 开发态会报 “innerHTML prop will override its children”。
 * 这里让库保持无 innerHTML 的原生渲染，再在 DOM 层替换，视觉与行为相同且控制台干净。
 */
import { nextTick, type DirectiveBinding, type ObjectDirective } from 'vue'
import { ElLoading } from 'element-plus'
import { MOUSSE_LOADING_SVG, MOUSSE_LOADING_VIEW_BOX } from '@/config/loading'

/** Element Plus 自带 v-loading 指令，保留其显示延迟、遮罩与区域加载逻辑。 */
const base = (ElLoading as unknown as { directive: any }).directive

function stripLibrarySvgAttrs(el: HTMLElement): void {
  el.removeAttribute('element-loading-svg')
  el.removeAttribute('element-loading-svg-view-box')
}

function paintSwirl(el: HTMLElement): void {
  const svg = el.querySelector<SVGSVGElement>('.el-loading-spinner .circular')
  if (!svg || svg.dataset.msSwirl === '1') return
  // 内容来自仓库内常量而非用户输入；用 XML 解析后导入节点，避免 innerHTML 注入面。
  const parsed = new DOMParser().parseFromString(
    `<svg xmlns="http://www.w3.org/2000/svg">${MOUSSE_LOADING_SVG}</svg>`,
    'image/svg+xml'
  )
  if (parsed.querySelector('parsererror')) return
  const nodes = Array.from(parsed.documentElement.childNodes, (node) => document.importNode(node, true))
  svg.setAttribute('viewBox', MOUSSE_LOADING_VIEW_BOX)
  svg.replaceChildren(...nodes)
  svg.dataset.msSwirl = '1'
}

function schedulePaint(el: HTMLElement): void {
  // 遮罩实例可能在下一帧才挂到目标节点；两帧都尝试，幂等替换。
  nextTick(() => {
    paintSwirl(el)
    requestAnimationFrame(() => paintSwirl(el))
  })
}

export const mousseLoading: ObjectDirective<HTMLElement> = {
  mounted(el: HTMLElement, binding: DirectiveBinding) {
    stripLibrarySvgAttrs(el)
    base.mounted?.(el, binding)
    schedulePaint(el)
  },
  updated(el: HTMLElement, binding: DirectiveBinding) {
    stripLibrarySvgAttrs(el)
    base.updated?.(el, binding)
    schedulePaint(el)
  },
  unmounted(el: HTMLElement) {
    base.unmounted?.(el)
  }
}

export default mousseLoading
