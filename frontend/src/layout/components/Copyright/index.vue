<template>
  <footer v-if="visible" class="copyright">
    <!--
      版本号即入口：点开是系统更新日志（不是连点彩蛋）。
      用 button 而不是 span + @click：键盘可聚焦、可回车触发，读屏也会读出「按钮」。
    -->
    <button
      type="button"
      class="copyright__version"
      title="查看系统更新日志"
      @click="changelogOpen = true"
    >
      {{ content }}
    </button>
    <MousseChangelog v-model="changelogOpen" />
  </footer>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import useSettingsStore from '@/store/modules/settings'
import MousseChangelog from '@/components/MousseChangelog/index.vue'

const settingsStore = useSettingsStore()

const visible = computed(() => settingsStore.footerVisible)
const content = computed(() => settingsStore.footerContent)
const changelogOpen = ref(false)
</script>

<style scoped>
/*
 * 版权条挂在侧边栏底部（侧栏是 flex 列：Logo / 菜单滚动区 / 本行），
 * 不再压住内容区，也不占内容区高度。
 * 颜色按侧栏主题走：theme-dark 用白字，theme-light 用文字色变量（暗色模式下自动变浅）。
 */
.copyright {
  flex: 0 0 auto;
  padding: 8px 12px;
  text-align: center;
  font-size: 12px;
  line-height: 18px;
  color: rgba(255, 255, 255, 0.55);
  border-top: 1px solid rgba(255, 255, 255, 0.12);
  /* 侧栏展开时宽度 200px，长文案不换行 */
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.theme-light .copyright {
  /* secondary 在白底上只有 2.9:1，版权条用小字，取 regular 才够读 */
  color: var(--el-text-color-regular);
  border-top-color: var(--el-border-color-lighter);
}

/*
 * 版本号按钮：继承版权条的小字与颜色，只在悬停 / 键盘聚焦时提示「这里可以点」。
 * 深色侧栏（theme-dark）悬停走白字，浅色侧栏走主色——两边都保持在各自底上的对比度。
 */
.copyright__version {
  max-width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  font: inherit;
  color: inherit;
  line-height: inherit;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  cursor: pointer;
}

.copyright__version:hover {
  color: var(--el-color-primary);
}

.theme-dark .copyright__version:hover {
  color: #fff;
}

.copyright__version:focus-visible {
  outline: 2px solid var(--el-color-primary);
  outline-offset: 2px;
  border-radius: var(--ms-radius-xs);
}

/*
 * 收起侧栏（54px）时整条不可见，但保留占位。
 * 这里必须用 visibility 而不是 v-if / display:none：后两者会让菜单区高度在
 * 切换的第一帧跳 35px，el-scrollbar 立刻重算滚动条，展开收起就掉帧。
 */
.hideSidebar .copyright {
  visibility: hidden;
}
</style>
