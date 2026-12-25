import { createWebHistory, createRouter } from 'vue-router'
import Layout from '@/layout/index.vue'

/**
 * 路由 meta 约定：
 * hidden: true 不在侧边栏展示；alwaysShow 始终展示父级；redirect: 'noRedirect' 面包屑不可点击；
 * title 侧边栏/面包屑标题；icon 对应 src/assets/icons/svg；activeMenu 指定高亮菜单。
 */
export const constantRoutes = [
  {
    path: '/redirect',
    component: Layout,
    hidden: true,
    children: [{ path: '/redirect/:path(.*)', component: () => import('@/views/redirect/index.vue') }]
  },
  { path: '/login', component: () => import('@/views/login.vue'), hidden: true },
  { path: '/register', component: () => import('@/views/register.vue'), hidden: true },
  { path: '/401', component: () => import('@/views/error/401.vue'), hidden: true },
  {
    path: '',
    component: Layout,
    redirect: '/index',
    children: [
      {
        path: '/index',
        component: () => import('@/views/index.vue'),
        name: 'Index',
        meta: { title: '首页', icon: 'dashboard', affix: true }
      }
    ]
  },
  { path: '/lock', component: () => import('@/views/lock.vue'), hidden: true, meta: { title: '锁定屏幕' } },
  {
    path: '/user',
    component: Layout,
    hidden: true,
    redirect: 'noredirect',
    children: [
      {
        path: 'profile/:activeTab?',
        component: () => import('@/views/system/user/profile/index.vue'),
        name: 'Profile',
        meta: { title: '个人中心', icon: 'user' }
      }
    ]
  },
  {
    // 操作指南：顶栏图标入口新标签页打开。不套 Layout——整页只留指南自身的页头；
    // 仍是站内静态路由，登录态、主题与 base 解析都与系统一致。不进侧边栏、不占菜单与权限码。
    path: '/guide',
    component: () => import('@/views/guide/index.vue'),
    name: 'MousseGuide',
    hidden: true,
    meta: { title: '操作指南' }
  },
  // 兜底路由必须最后注册；动态菜单由守卫 addRoute 追加。
  { path: '/:pathMatch(.*)*', component: () => import('@/views/error/404.vue'), hidden: true }
]

// 需要权限但不出现在侧边栏的原生页面
export const dynamicRoutes = [
  {
    path: '/system/role-auth',
    component: Layout,
    hidden: true,
    permissions: ['system:role:edit'],
    children: [
      {
        path: 'user/:roleId(\\d+)',
        component: () => import('@/views/system/role/authUser.vue'),
        name: 'AuthUser',
        meta: { title: '分配用户', activeMenu: '/system/role' }
      }
    ]
  },
  {
    path: '/system/dict-data',
    component: Layout,
    hidden: true,
    permissions: ['system:dict:list'],
    children: [
      {
        path: 'index/:dictId(\\d+)',
        component: () => import('@/views/system/dict/data.vue'),
        name: 'Data',
        meta: { title: '字典数据', activeMenu: '/system/dict' }
      }
    ]
  },
  {
    path: '/monitor/job-log',
    component: Layout,
    hidden: true,
    permissions: ['monitor:job:list'],
    children: [
      {
        path: 'index/:jobId(\\d+)',
        component: () => import('@/views/monitor/job/log.vue'),
        name: 'JobLog',
        meta: { title: '调度日志', activeMenu: '/monitor/job' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes: constantRoutes,
  scrollBehavior(_to, _from, savedPosition) {
    return savedPosition || { top: 0 }
  }
})

export default router
