<template>
  <div :class="['sidebar-theme-wrapper', {'has-logo':showLogo}, sideTheme]" class="sidebar-container">
    <logo v-if="showLogo" :collapse="isCollapse" />
    <el-scrollbar wrap-class="scrollbar-wrapper">
      <!-- ⑥：unique-opened=false 普通样式——多级菜单可同时展开（原手风琴只允许一个展开） -->
      <el-menu
        ref="menuRef"
        :default-active="activeMenu"
        :collapse="isCollapse"
        :background-color="getMenuBackground"
        :text-color="getMenuTextColor"
        :unique-opened="false"
        :active-text-color="theme"
        :collapse-transition="false"
        mode="vertical"
        :class="sideTheme"
      >
        <sidebar-item
          v-for="(route, index) in sidebarRouters"
          :key="route.path + index"
          :item="route"
          :base-path="route.path"
        />
      </el-menu>
    </el-scrollbar>
    <!-- 版权条在菜单滚动区之外、贴侧栏底部；收起时用 CSS 隐藏而不卸载，
         否则展开 / 收起瞬间菜单区高度会跳 35px，el-scrollbar 跟着重算（掉帧） -->
    <copyright />
  </div>
</template>

<script setup lang="ts">
import Logo from './Logo.vue'
import SidebarItem from './SidebarItem.vue'
import Copyright from '../Copyright/index.vue'
import variables from '@/assets/styles/variables.module.scss'
import useAppStore from '@/store/modules/app'
import useSettingsStore from '@/store/modules/settings'
import usePermissionStore from '@/store/modules/permission'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const settingsStore = useSettingsStore()
const permissionStore = usePermissionStore()

const sidebarRouters = computed(() => permissionStore.sidebarRouters)
const showLogo = computed(() => settingsStore.sidebarLogo)
const sideTheme = computed(() => settingsStore.sideTheme)
const theme = computed(() => settingsStore.theme)
const isCollapse = computed(() => !appStore.sidebar.opened)

// 获取菜单背景色
const getMenuBackground = computed(() => {
  if (settingsStore.isDark) {
    return 'var(--sidebar-bg)'
  }
  return sideTheme.value === 'theme-dark' ? variables.menuBg : variables.menuLightBg
})

// 获取菜单文字颜色
const getMenuTextColor = computed(() => {
  if (settingsStore.isDark) {
    return 'var(--sidebar-text)'
  }
  return sideTheme.value === 'theme-dark' ? variables.menuText : variables.menuLightText
})

const activeMenu = computed(() => {
  const { meta, path } = route
  if (meta.activeMenu) {
    return meta.activeMenu
  }
  return path
})

/** el-menu 实例：只用到它 expose 出的 updateActiveIndex，故按结构类型声明，不引 element-plus 内部类型 */
const menuRef = ref<{ updateActiveIndex: (index: string) => void }>()

/**
 * 导航失败时把菜单高亮拉回当前路由。
 *
 * 菜单项的选中态由 el-menu 内部的 activeIndex 驱动、**不看路由**（菜单项里 active = index === rootMenu.activeIndex）：
 * 点菜单项时 el-menu 先把高亮切到被点的那一项，导航才是之后才发生的事。若这次导航被目标页面的离开守卫拦下
 * （如流程配置页「本页有未提交的改动」选「留在本页」→ next(false)），route.path 没变则 activeMenu 也没变，
 * 而 el-menu 只在 default-active **变化**时才重新同步，于是高亮就永久停在「点了但没进去」的那一项上。
 * 故在导航以失败收尾时（afterEach 的 failure 非空，含离开守卫拦截与浏览器后退被拦两种）重新同步一次；
 * 正常导航 failure 为空、这里什么都不做，点击时的即时高亮不受影响。
 *
 * 注：本页不是侧边栏菜单项时 el-menu 找不到对应 index、会退回保留被点的项，此处不再纠正——
 * 那种路由上本来就没有对应的高亮项可还原。
 */
const removeAfterEachHook = router.afterEach((_to, _from, failure) => {
  if (failure) {
    menuRef.value?.updateActiveIndex(activeMenu.value)
  }
})
onUnmounted(removeAfterEachHook)
</script>

<style lang="scss" scoped>
.sidebar-container {
  background-color: v-bind(getMenuBackground);
  
  .scrollbar-wrapper {
    background-color: v-bind(getMenuBackground);
  }

  .el-menu {
    border: none;
    height: 100%;
    width: 100% !important;
    
    .el-menu-item, .el-sub-menu__title {
      &:hover {
        background-color: var(--menu-hover, rgba(0, 0, 0, 0.06)) !important;
      }
    }

    .el-menu-item {
      color: v-bind(getMenuTextColor);
      
      &.is-active {
        color: var(--menu-active-text, #409eff);
        background-color: var(--menu-hover, rgba(0, 0, 0, 0.06)) !important;
      }
    }

    .el-sub-menu__title {
      color: v-bind(getMenuTextColor);
    }
  }
}
</style>
