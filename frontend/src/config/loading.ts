/**
 * 慕斯漩涡加载动效的矢量源。
 *
 * 三段圆头弧线由外到内依次收拢，中心一颗小圆点随之亮起。
 * 动效与亮暗/皮肤适配统一由 assets/styles/loading.scss 接管，此处只提供图形。
 */
export const MOUSSE_LOADING_VIEW_BOX = '0 0 48 48'

export const MOUSSE_LOADING_SVG = [
  '<circle class="ms-swirl-arc ms-swirl-arc--outer" cx="24" cy="24" r="18" fill="none" stroke-width="3" stroke-linecap="round" stroke-dasharray="88 26" />',
  '<circle class="ms-swirl-arc ms-swirl-arc--middle" cx="24" cy="24" r="11.5" fill="none" stroke-width="3" stroke-linecap="round" stroke-dasharray="54 19" />',
  '<circle class="ms-swirl-arc ms-swirl-arc--inner" cx="24" cy="24" r="5.5" fill="none" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="24 11" />',
  '<circle class="ms-swirl-dot" cx="24" cy="24" r="1.9" stroke="none" />'
].join('')
