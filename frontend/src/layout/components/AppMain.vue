<template>
  <section class="app-main">
    <router-view v-slot="{ Component, route }">
      <!-- 页面外壳：报头与页面内容包在同一个按路由重建的单元里，作为一次过渡的载荷，
           旧页离场时旧报头一起淡出、新页入场时新报头一起淡入。
           管理页皮肤类挂在外壳上（而不是 .app-main）：离场期间旧外壳仍带旧页的类，
           切换管理页 / 业务页时旧页不会被新页的皮肤规则中途重排。 -->
      <transition name="fade-transform" mode="out-in">
        <div :key="route.path" class="ms-page-shell" :class="{ 'ms-admin-skin': showAdminHeader }">
          <!-- 系统管理 / 系统监控页面统一补一层页面报头，标题取菜单名，不逐页硬编码；
               Druid 是整页内嵌页，不套这层壳。报头右侧留动作挂载点，页面里的操作行
               通过 Teleport 收到这里；挂载点随外壳先于页面创建，页面里的 Teleport 用 defer 兜住时序。 -->
          <div v-if="showAdminHeader" class="ms-admin-skin__header">
            <MoussePageHeader :description="adminDescription" />
            <div id="ms-admin-header-actions" class="ms-admin-skin__actions" />
          </div>
          <component v-if="!route.meta.link" :is="Component" />
        </div>
      </transition>
    </router-view>
    <iframe-toggle :views="iframeViews" />
  </section>
</template>

<script setup lang="ts">
import iframeToggle from './IframeToggle/index.vue'
import MoussePageHeader from '@/components/MoussePageHeader/index.vue'

const route = useRoute()
const router = useRouter()
/** 内嵌 link 路由的 iframe 实例（原生内链能力；当前菜单未使用，保留能力） */
const iframeViews = ref<any[]>([])

/** 系统管理 / 系统监控路由：统一套管理页皮肤 */
const ADMIN_PREFIXES = ['/system', '/monitor']
/** 整页工具或内嵌页：不加报头、不做表单区美化（Druid） */
const ADMIN_HEADER_EXCLUDE = new Set(['/monitor/druid'])

const isAdminPath = (path: string) => ADMIN_PREFIXES.some((prefix) => path === prefix || path.startsWith(`${prefix}/`))
const hasAdminHeader = (path: string) => isAdminPath(path) && !ADMIN_HEADER_EXCLUDE.has(path)
const showAdminHeader = computed(() => hasAdminHeader(route.path))

/**
 * 管理页动作按钮的离场残影。
 * 页面组件卸载时 Teleport 会把按钮从 DOM 移除，而外壳还在淡出；导航确认前克隆一份
 * 留在同一容器里，克隆节点不归 Vue 管，随旧外壳一起淡出，不接收交互。
 */
let ghostActions: HTMLElement | null = null

function addGhostAdminActions(): void {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  if (ghostActions?.isConnected) return
  const target = document.getElementById('ms-admin-header-actions')
  if (!target || target.childElementCount === 0) return
  const ghost = document.createElement('div')
  ghost.className = 'ms-admin-skin__actions-ghost'
  ghost.setAttribute('aria-hidden', 'true')
  ghost.setAttribute('inert', '')
  for (const child of Array.from(target.children)) ghost.appendChild(child.cloneNode(true))
  target.appendChild(ghost)
  ghostActions = ghost
}

function removeGhostAdminActions(): void {
  ghostActions?.remove()
  ghostActions = null
}

const stopBeforeResolve = router.beforeResolve((to, from) => {
  if (to.path !== from.path && hasAdminHeader(from.path)) addGhostAdminActions()
  return true
})

const stopAfterEach = router.afterEach((to, from, failure) => {
  if (failure || to.path === from.path) removeGhostAdminActions()
})

onUnmounted(() => {
  stopBeforeResolve()
  stopAfterEach()
  removeGhostAdminActions()
})

/** 管理页报头的用途说明：写「这一页解决什么」，未命中时只显示标题。 */
const ADMIN_DESCRIPTIONS: Array<[string, string]> = [
  ['/system/user', '维护用户工号、昵称、所属部门与科室、角色，可按科室与角色筛选、导入导出并重置密码。'],
  ['/system/role-auth', '为指定角色分配用户，批量调整角色的成员范围。'],
  ['/system/role', '维护角色与菜单权限，并把角色分配给用户。'],
  ['/system/menu', '维护菜单、按钮与路由结构，控制各角色可见的功能。'],
  ['/system/dept', '维护组织架构与部门层级，供人员归属与数据范围使用。'],
  ['/system/post', '维护岗位名称与显示顺序，供用户与组织配置使用。'],
  ['/system/dict-data', '维护指定字典类型下的字典值，供下拉选项与状态文案使用。'],
  ['/system/dict', '维护系统字典，为下拉选项和状态文案提供统一取值。'],
  ['/system/config', '维护系统运行参数，修改后按参数说明即时或重启生效。'],
  ['/system/notice', '发布与维护系统公告，查看公告的阅读情况。'],
  ['/system/log/operlog', '查看系统操作日志，按操作人、模块与结果检索审计记录。'],
  ['/system/log/logininfor', '查看登录日志，按工号跟踪登录来源与成功失败情况。'],
  ['/monitor/operlog', '查看系统操作日志，按操作人、模块与结果检索审计记录。'],
  ['/monitor/logininfor', '查看登录日志，按工号跟踪登录来源与成功失败情况。'],
  ['/monitor/online', '查看当前在线会话，必要时强制退出指定工号。'],
  ['/monitor/job-log', '查看定时任务的调度日志，按执行结果排查任务问题。'],
  ['/monitor/job', '维护定时任务与执行策略，查看调度日志。'],
  ['/monitor/server', '查看服务器 CPU、内存、磁盘与运行状态。'],
  ['/monitor/cacheList', '查看缓存键列表，按名称检索并清理指定缓存。'],
  ['/monitor/cache/cacheList', '查看缓存键列表，按名称检索并清理指定缓存。'],
  ['/monitor/cache', '查看缓存运行状态与键空间使用情况。']
]

const adminDescription = computed(() => {
  const hit = ADMIN_DESCRIPTIONS.find(([prefix]) => route.path === prefix || route.path.startsWith(`${prefix}/`))
  return hit ? hit[1] : ''
})

/** 进入 link 路由时登记一份 iframe 实例；同一路径只登记一次，切走不销毁 */
function addIframe(): void {
  if (!route.meta.link) return
  if (iframeViews.value.some((view) => view.path === route.path)) return
  iframeViews.value.push({
    path: route.path,
    fullPath: route.fullPath,
    query: route.query,
    meta: route.meta,
    title: route.meta?.title || 'no-name'
  })
}

watchEffect(() => {
  addIframe()
})
</script>

<style lang="scss" scoped>
.app-main {
  /* 50 = navbar 高度 */
  min-height: calc(100vh - 50px);
  width: 100%;
  position: relative;
  overflow: hidden;
}

/* 管理页报头与内容区左右对齐（内容区 .app-container 自带 20px 内边距） */
.ms-admin-skin__header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 20px 0;
}

.ms-admin-skin__header :deep(.ms-page-header) {
  flex: 1;
  margin-bottom: 0;
}

/* 页面操作行（Teleport 挂载点）：横向排开，不再占页面里的一整行 */
.ms-admin-skin__actions {
  display: flex;
  flex: none;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.fixed-header + .app-main {
  overflow-y: auto;
  scrollbar-gutter: auto;
  height: calc(100vh - 50px);
  min-height: 0px;
  margin-top: 50px;
}

@media screen and (max-width: 991px) {
  .fixed-header + .app-main {
    padding-bottom: max(60px, calc(env(safe-area-inset-bottom) + 40px));
    overscroll-behavior-y: none;
  }
}
</style>

<style lang="scss">
/* 管理页动作按钮的离场残影：display: contents 让克隆出的操作行直接参与动作区 flex 排布 */
.ms-admin-skin__actions-ghost {
  display: contents;
  pointer-events: none;
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background-color: var(--el-fill-color);
}

::-webkit-scrollbar-thumb {
  background-color: var(--el-text-color-disabled);
  border-radius: var(--ms-radius-sm);
}
</style>
