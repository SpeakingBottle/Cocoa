/**
 * 慕斯默认设置。版本号是界面展示的单一来源：页脚、登录页与更新日志当前版本都读取此处，
 * 发版时与 config/releaseNotes.ts、package.json 同步。
 */
const version = '0.1.0'

export default {
  version,
  /** 页面标题，由 VITE_APP_TITLE 注入 */
  title: import.meta.env.VITE_APP_TITLE,
  /** 侧边栏主题：theme-dark 深色 / theme-light 浅色 */
  sideTheme: 'theme-dark',
  /** 是否显示原生布局设置入口（风味皮肤统一从皮肤抽屉选择） */
  showSettings: false,
  /** 菜单导航模式：1 纯左侧，2 混合，3 纯顶部 */
  navType: 1,
  fixedHeader: true,
  sidebarLogo: true,
  dynamicTitle: false,
  footerVisible: true,
  /** 页脚版权位只写系统版本，与侧栏底部显示同一行文字 */
  footerContent: `系统版本 v${version}`
}
