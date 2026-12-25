<template>
  <div>
    <el-icon class="screenfull-icon" @click="toggle">
      <FullScreen v-if="!isFullscreen" />
      <Aim v-else />
    </el-icon>
  </div>
</template>

<script setup lang="ts">
import { useFullscreen } from '@vueuse/core'

const { isFullscreen, toggle } = useFullscreen()
</script>

<style lang='scss' scoped>
/* 与顶栏其它图标同尺寸、同色（颜色随 .right-menu-item 继承），vertical-align 让图标在 50px 行内居中 */
.screenfull-icon {
  cursor: pointer;
  font-size: var(--ms-icon-md);
  vertical-align: middle;
}
</style>