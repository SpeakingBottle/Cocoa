/**
 * vue 全局属性类型增强。
 *
 * 用途：为 main.ts / plugins/index.ts 注册到 app.config.globalProperties 的
 * 全局属性补上类型声明，使 `getCurrentInstance().proxy.xxx`（含模板里的
 * `proxy.$modal` / `proxy.parseTime` 等）通过类型检查——这些属性运行期确实
 * 存在，只是 TS 不知道，此前一律报 TS2339「属性不存在」。
 *
 * ⚠️ 两点不可改：
 *  1. 顶部 `export {}` 不可删：它使本文件成为「模块」，下面的 declare module
 *     才是**模块增强**。删掉后会退化为环境模块声明，整体遮蔽 vue 包
 *     （global.d.ts 曾因此长期遮蔽 vue、令 vue 全部导出失效，见该文件的注释）。
 *  2. 注册新的全局属性时务必同步在此补一行，否则调用处报 TS2339。
 */
export {}

declare module 'vue' {
  interface ComponentCustomProperties {
    // ---- main.ts：app.config.globalProperties.xxx ----
    useDict: typeof import('@/utils/dict')['useDict']
    download: typeof import('@/utils/request')['download']
    parseTime: typeof import('@/utils/ruoyi')['parseTime']
    resetForm: typeof import('@/utils/ruoyi')['resetForm']
    handleTree: typeof import('@/utils/ruoyi')['handleTree']
    addDateRange: typeof import('@/utils/ruoyi')['addDateRange']
    getConfigKey: typeof import('@/api/system/config')['getConfigKey']
    selectDictLabel: typeof import('@/utils/ruoyi')['selectDictLabel']
    selectDictLabels: typeof import('@/utils/ruoyi')['selectDictLabels']

    // ---- plugins/index.ts：app.config.globalProperties.$xxx ----
    $tab: typeof import('@/plugins/tab')['default']
    $auth: typeof import('@/plugins/auth')['default']
    $cache: typeof import('@/plugins/cache')['default']
    $modal: typeof import('@/plugins/modal')['default']
    $download: typeof import('@/plugins/download')['default']
  }
}
