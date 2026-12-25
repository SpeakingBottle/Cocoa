<template>
  <router-view />
</template>

<script setup lang="ts">
import useSettingsStore from '@/store/modules/settings'
import { handleThemeStyle } from '@/utils/theme'

const settingsStore = useSettingsStore()

onMounted(() => {
  nextTick(() => {
    // 初始化主题样式
    handleThemeStyle(settingsStore.theme)
  })
})

// 外观模式为「跟随系统」时，系统主题变化只改 html.dark，不会经过 store action；
// 这里统一跟随实际明暗重算主色，避免暗色下 --el-color-primary-light-* 仍是浅色系列。
watch(
  () => settingsStore.isDark,
  () => {
    nextTick(() => {
      handleThemeStyle(settingsStore.theme)
    })
  }
)
</script>
