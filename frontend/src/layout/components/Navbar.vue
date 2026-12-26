<template>
  <div class="navbar" :class="'nav' + settingsStore.navType">
    <hamburger id="hamburger-container" :is-active="appStore.sidebar.opened" class="hamburger-container" @toggle-click="toggleSideBar" />
    <breadcrumb v-if="settingsStore.navType == 1" id="breadcrumb-container" class="breadcrumb-container" />
    <top-nav v-if="settingsStore.navType == 2" id="topmenu-container" class="topmenu-container" />
    <template v-if="settingsStore.navType == 3">
      <logo v-show="settingsStore.sidebarLogo" :collapse="false" />
      <top-bar id="topbar-container" class="topbar-container" />
    </template>

    <div class="right-menu">
      <!-- 操作指南：新标签页打开独立整页 /guide（不套 Layout），不打断当前页面 -->
      <el-tooltip content="操作指南" effect="dark" placement="bottom">
        <div class="right-menu-item hover-effect guide-entry" @click="openGuide">
          <el-icon><Memo /></el-icon>
        </div>
      </el-tooltip>

      <el-tooltip content="菜单搜索" effect="dark" placement="bottom">
        <header-search id="header-search" class="right-menu-item" />
      </el-tooltip>

      <el-tooltip :content="isFullscreen ? '退出全屏' : '全屏'" effect="dark" placement="bottom">
        <screenfull id="screenfull" class="right-menu-item hover-effect" />
      </el-tooltip>

      <el-tooltip content="主题皮肤" effect="dark" placement="bottom">
        <div class="right-menu-item hover-effect theme-switch-wrapper" @click="openSkin">
          <el-icon><Brush /></el-icon>
        </div>
      </el-tooltip>

      <!-- 顶栏铃铛：若依原生公告已读（sys_notice / sys_notice_read）。 -->
      <header-notice id="header-notice" class="right-menu-item hover-effect" />

      <el-dropdown class="avatar-container right-menu-item hover-effect" trigger="hover" @command="handleCommand">
        <div class="avatar-wrapper">
          <img :src="userStore.avatar" class="user-avatar" alt="当前用户头像" />
          <span class="user-nickname">{{ userDisplayName }}</span>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <router-link to="/user/profile">
              <el-dropdown-item>个人中心</el-dropdown-item>
            </router-link>
            <el-dropdown-item v-if="settingsStore.showSettings" command="setLayout">布局设置</el-dropdown-item>
            <el-dropdown-item command="lockScreen">锁定屏幕</el-dropdown-item>
            <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ElMessageBox } from 'element-plus'
import { useFullscreen } from '@vueuse/core'
import Breadcrumb from '@/components/Breadcrumb/index.vue'
import TopNav from './TopNav/index.vue'
import TopBar from './TopBar/index.vue'
import Logo from './Sidebar/Logo.vue'
import Hamburger from '@/components/Hamburger/index.vue'
import Screenfull from '@/components/Screenfull/index.vue'
import HeaderSearch from '@/components/HeaderSearch/index.vue'
import HeaderNotice from './HeaderNotice/index.vue'
import useAppStore from '@/store/modules/app'
import useUserStore from '@/store/modules/user'
import useLockStore from '@/store/modules/lock'
import useSettingsStore from '@/store/modules/settings'
import { formatPersonName } from '@/utils/person'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()
const lockStore = useLockStore()
const settingsStore = useSettingsStore()
const { isFullscreen } = useFullscreen()
/** 顶部人员身份统一展示为「昵称+工号」。 */
const userDisplayName = computed(() => formatPersonName(userStore.nickName, userStore.name))

const emits = defineEmits(['setLayout', 'openSkin'])

function toggleSideBar(): void {
  appStore.toggleSideBar()
}

function handleCommand(command: string): void {
  if (command === 'setLayout') emits('setLayout')
  else if (command === 'lockScreen') lockScreen()
  else if (command === 'logout') logout()
}

function logout(): void {
  ElMessageBox.confirm('确定退出系统吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
    .then(() => userStore.logOut().then(() => (location.href = '/index')))
    .catch(() => {})
}

/** 操作指南：按路由解析出带 base 的地址后新开标签页；被浏览器拦截时退回当前页跳转。 */
function openGuide(): void {
  const { href } = router.resolve({ path: '/guide' })
  const opened = window.open(href, '_blank')
  if (!opened) router.push('/guide')
}

/** 主题皮肤入口：布局层打开抽屉，Navbar 只负责发出事件。 */
function openSkin(): void {
  emits('openSkin')
}

function lockScreen(): void {
  lockStore.lockScreen(route.fullPath)
  router.push('/lock')
}
</script>

<style lang="scss" scoped>
.navbar.nav3 .hamburger-container {
  display: none !important;
}

.navbar {
  height: 50px;
  overflow: hidden;
  position: relative;
  background: var(--navbar-bg);
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  box-sizing: border-box;

  .hamburger-container {
    line-height: 46px;
    height: 100%;
    cursor: pointer;
    transition: background 0.3s;
    -webkit-tap-highlight-color: transparent;
    display: flex;
    align-items: center;
    flex-shrink: 0;
    margin-right: 8px;

    &:hover {
      background: color-mix(in srgb, var(--el-text-color-primary) 5%, transparent);
    }
  }

  .breadcrumb-container {
    flex-shrink: 0;
  }

  .topmenu-container {
    position: absolute;
    left: 50px;
  }

  .topbar-container {
    flex: 1;
    min-width: 0;
    display: flex;
    align-items: center;
    overflow: hidden;
    margin-left: 8px;
  }

  .right-menu {
    height: 100%;
    line-height: 50px;
    display: flex;
    align-items: center;
    margin-left: auto;

    &:focus {
      outline: none;
    }

    .right-menu-item {
      display: inline-block;
      padding: 0 8px;
      height: 100%;
      font-size: var(--ms-icon-md);
      color: var(--el-text-color-regular);
      vertical-align: text-bottom;

      &.hover-effect {
        cursor: pointer;
        transition: background 0.3s;

        &:hover {
          background: color-mix(in srgb, var(--el-text-color-primary) 5%, transparent);
        }
      }

      :deep(svg) {
        transition: transform 0.3s;
      }

      :deep(svg:hover) {
        transform: scale(1.15);
      }

      &.theme-switch-wrapper {
        display: flex;
        align-items: center;
      }

      /* 操作指南入口：与左右图标同一行高与颜色，图标垂直居中 */
      &.guide-entry {
        display: flex;
        align-items: center;
        font-size: var(--ms-icon-md);
      }
    }

    .avatar-container {
      margin-right: 0;
      padding-right: 8px;

      .avatar-wrapper {
        margin-top: 10px;
        position: relative;

        .user-avatar {
          cursor: pointer;
          width: 30px;
          height: 30px;
          margin-right: 8px;
          border-radius: var(--ms-radius-circle);
          object-fit: cover;
        }

        .user-nickname {
          position: relative;
          left: 0;
          bottom: 10px;
          font-size: 14px;
          font-weight: bold;
        }
      }
    }
  }
}
</style>
