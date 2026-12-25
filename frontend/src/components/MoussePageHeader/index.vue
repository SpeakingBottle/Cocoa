<template>
  <!-- 页面报头：页面名取左侧菜单名（route.meta.title）+ 一句用途 + 页面级操作。 -->
  <div class="ms-page-header">
    <div class="ms-page-header__main">
      <h1 class="ms-page-header__title">{{ pageTitle }}</h1>
      <p v-if="description" class="ms-page-header__desc">{{ description }}</p>
    </div>
    <div v-if="$slots.actions || $slots.default" class="ms-page-header__actions">
      <slot name="actions" />
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
defineOptions({ name: 'MoussePageHeader' })
defineProps({
  /** 一句话说清「这一页是什么 + 在这里做什么」，显示在标题下方 */
  description: {
    type: String,
    default: ''
  }
})

const route = useRoute()
const pageTitle = computed(() => String(route.meta.title || ''))
</script>
