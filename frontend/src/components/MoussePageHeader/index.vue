<template>
  <header class="ms-page-header">
    <div class="ms-page-header__text">
      <h2 class="ms-page-header__title">{{ pageTitle }}</h2>
      <p v-if="description" class="ms-page-header__desc">{{ description }}</p>
    </div>
    <div v-if="$slots.default" class="ms-page-header__actions">
      <slot />
    </div>
  </header>
</template>

<script setup lang="ts">
/** 页面报头：标题读取当前路由 meta.title，说明由页面传入，可选右侧操作插槽。 */
defineOptions({ name: 'MoussePageHeader' })
defineProps({
  description: { type: String, default: '' }
})
const route = useRoute()
const pageTitle = computed(() => String(route.meta?.title || ''))
</script>

<style scoped lang="scss">
.ms-page-header {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px 20px;
  margin-bottom: 16px;

  &__text {
    min-width: 0;
  }

  &__title {
    margin: 0;
    font-size: var(--ms-text-lg);
    font-weight: var(--ms-weight-semibold);
    line-height: 1.4;
    color: var(--el-text-color-primary);
  }

  &__desc {
    margin: 6px 0 0;
    font-size: var(--ms-text-sm);
    line-height: 1.65;
    color: var(--el-text-color-secondary);
  }

  &__actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
}
</style>
