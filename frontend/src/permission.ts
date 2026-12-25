import router from './router'
import { ElMessage } from 'element-plus'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'
import { getToken } from '@/utils/auth'
import { isHttp, isPathMatch, isSafeInternalPath } from '@/utils/validate'
import { isRelogin } from '@/utils/request'
import useUserStore from '@/store/modules/user'
import useLockStore from '@/store/modules/lock'
import useSettingsStore from '@/store/modules/settings'
import usePermissionStore from '@/store/modules/permission'

NProgress.configure({ showSpinner: false })

const whiteList = ['/login', '/register']

const isWhiteList = (path: string): boolean => {
  return whiteList.some((pattern: string) => isPathMatch(pattern, path))
}

router.beforeEach(async (to, from) => {
  NProgress.start()
  if (getToken()) {
    to.meta.title && useSettingsStore().setTitle(to.meta.title as string)
    const isLock = useLockStore().isLock
    if (to.path === '/login') {
      NProgress.done()
      return { path: '/' }
    }
    if (isWhiteList(to.path)) {
      return true
    }
    if (isLock && to.path !== '/lock') {
      NProgress.done()
      return { path: '/lock' }
    }
    if (!isLock && to.path === '/lock') {
      NProgress.done()
      return { path: '/' }
    }
    if (useUserStore().roles.length === 0) {
      isRelogin.show = true
      try {
        // 拉取user_info信息
        await useUserStore().getInfo()
        isRelogin.show = false
        // 根据 roles 权限生成可访问的路由
        const accessRoutes = await usePermissionStore().generateRoutes()
        accessRoutes.forEach((route: any) => {
          // 先判类型：菜单数据异常时 route.path 可能不是字符串，isHttp 内部用 indexOf 会抛错，
          // 一旦抛出会被下面的 catch 当成登录失败强制登出，且此时动态路由只注册了一半。
          if (typeof route.path === 'string' && !isHttp(route.path)) {
            router.addRoute(route)
          }
        })
        // 重新导航到目标路由，确保动态路由已注册。
        // 只按 URL 重新解析（传 path 而非展开 to）：展开会把「动态路由注册之前」解析出的
        // name/params/matched 一起带进重导航，vue-router 优先按 name 解析，可能落到另一条记录。
        // 注意：path 必须与 query/hash 分开传——vue-router 对字符串 path 只取 pathname 参与匹配，
        // 直接把 to.fullPath 当 path 会静默丢掉查询参数与 hash。
        const targetPath = isSafeInternalPath(to.path) ? to.path : '/'
        return { path: targetPath, query: to.query, hash: to.hash, replace: true }
      } catch (err) {
        await useUserStore().logOut()
        ElMessage.error(err instanceof Error ? err.message : String(err))
        return { path: '/' }
      }
    }
    return true
  } else {
    // 没有token
    if (isWhiteList(to.path)) {
      // 在免登录白名单，直接进入
      return true
    }
    NProgress.done()
    // 回跳地址只接受本站绝对路径（//evil、/\evil 会被浏览器解析到站外），并编码避免其中的 & # 破坏 query 解析
    const safeRedirect = isSafeInternalPath(to.fullPath) ? encodeURIComponent(to.fullPath) : '/'
    return `/login?redirect=${safeRedirect}` // 否则全部重定向到登录页
  }
})

router.afterEach(() => {
  NProgress.done()
})
