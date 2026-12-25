/**
 * 慕斯加载动效的矢量源：一笔圆头波纹。
 *
 * 只有一条线：从左到右轻轻起伏，再淡出重画。图形与首屏加载层、全站 v-loading
 * 共用，颜色跟随 currentColor，亮暗与各套皮肤自动适配。
 * 动效本身写在 assets/styles/loading.scss，此处只提供图形。
 */
export const MOUSSE_LOADING_VIEW_BOX = '0 0 48 48'

export const MOUSSE_LOADING_SVG =
  '<path class="ms-loading-wave" d="M7 25c4.5-9 8.5-9 13 0s8.5 9 13 0 5.5-6 8-4" pathLength="100" fill="none" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" />'
