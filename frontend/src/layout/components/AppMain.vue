<template>
  <section class="app-main ms-admin-skin">
    <router-view v-slot="{ Component, route }">
      <transition name="fade-transform" mode="out-in">
        <component v-if="!route.meta.link" :is="Component" :key="route.path" />
      </transition>
    </router-view>
    <iframe-toggle :views="iframeViews" />
  </section>
</template>

<script setup lang="ts">
import iframeToggle from './IframeToggle/index.vue'

const route = useRoute()
/** 若依原生内链 iframe 能力：同一路径只登记一次，切走后保活。 */
const iframeViews = ref<any[]>([])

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
  min-height: calc(100vh - 50px);
  width: 100%;
  position: relative;
  overflow: hidden;
}

.fixed-header + .app-main {
  overflow-y: auto;
  height: calc(100vh - 50px);
  min-height: 0;
  margin-top: 50px;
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
