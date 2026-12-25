import router from '@/router'

/**
 * 页面导航辅助（原若依标签页 API）。
 *
 * 系统不使用标签页、也不做页面缓存，这里只保留调用方仍在用的三个入口，
 * 口径从「维护页签」收为「路由跳转」：页面里的 `proxy.$tab.xxx` 不需要跟着改。
 */
export default {
  /** 关闭当前页并打开新页：没有页签，等价于直接跳转 */
  closeOpenPage(obj?: any) {
    if (obj !== undefined) {
      return router.push(obj)
    }
  },

  /** 关闭当前页：回到上一页（个人中心等页面的「关闭」按钮） */
  closePage(obj?: any) {
    if (obj !== undefined) {
      return router.push(obj)
    }
    return router.back()
  },

  /** 打开页：直接跳转；title 仅为兼容旧调用签名，页签已不存在 */
  openPage(_title: string, url: string, params?: any) {
    return router.push({ path: url, query: params })
  }
}
