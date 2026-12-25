<template>
  <el-drawer
    v-model="visible"
    :with-header="false"
    :size="drawerSize"
    direction="rtl"
    append-to-body
    class="ms-skin-drawer"
  >
    <div class="ms-skin-panel">
      <header class="ms-skin-head">
        <div class="ms-skin-head__text">
          <h3>主题皮肤</h3>
          <p>选择外观模式与皮肤，点击后立即生效</p>
        </div>
        <el-button text circle aria-label="关闭皮肤面板" @click="visible = false">
          <el-icon><Close /></el-icon>
        </el-button>
      </header>

      <section class="ms-skin-section">
        <h4 class="ms-skin-section__title">外观模式</h4>
        <div ref="modeAnchorRef" class="ms-mode-select">
          <el-select
            :model-value="settingsStore.colorModePreference"
            aria-label="外观模式"
            @change="handleModeChange"
          >
            <el-option label="跟随系统" value="auto" />
            <el-option label="浅色" value="light" />
            <el-option label="深色" value="dark" />
          </el-select>
        </div>
      </section>

      <section class="ms-skin-section ms-skin-section--skins">
        <div class="ms-skin-section__head">
          <h4 class="ms-skin-section__title">皮肤</h4>
          <span class="ms-skin-section__hint">{{ SKINS.length }} 套 · 浅深通用</span>
        </div>

        <div class="ms-skin-grid">
          <button
            v-for="skin in SKINS"
            :key="skin.key"
            type="button"
            class="ms-skin-card"
            :class="{ 'is-active': settingsStore.skin === skin.key }"
            :aria-pressed="settingsStore.skin === skin.key"
            @click="handleSkin(skin.key)"
          >
            <span class="ms-skin-thumb" :style="thumbStyle(skin)">
              <span class="ms-skin-thumb__side">
                <i /><i /><i />
              </span>
              <span class="ms-skin-thumb__main">
                <span class="ms-skin-thumb__bar" />
                <span class="ms-skin-thumb__card" />
                <span class="ms-skin-thumb__card ms-skin-thumb__card--short" />
              </span>
              <span v-if="settingsStore.skin === skin.key" class="ms-skin-thumb__check">
                <el-icon><Check /></el-icon>
              </span>
            </span>
            <span class="ms-skin-card__name">{{ skin.name }}</span>
          </button>
        </div>
      </section>
    </div>
  </el-drawer>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useWindowSize } from '@vueuse/core'
import useSettingsStore, { type ThemeColorMode } from '@/store/modules/settings'
import { useThemeMode } from '@/composables/useThemeMode'
import { SKINS, type SkinDef, type SkinKey } from '@/config/skins'

const settingsStore = useSettingsStore()
const { setMode } = useThemeMode()
const { width } = useWindowSize()

const visible = ref(false)
const modeAnchorRef = ref<HTMLElement>()
const drawerSize = computed(() => (width.value > 0 && width.value <= 640 ? '100%' : '380px'))

function openPanel(): void {
  visible.value = true
}

/** 下拉框 change 不带坐标：取控件中心作为圆形揭示的圆心 */
function handleModeChange(mode: ThemeColorMode): void {
  const rect = modeAnchorRef.value?.getBoundingClientRect()
  setMode(mode, rect ? { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 } : undefined)
}

function handleSkin(key: SkinKey): void {
  settingsStore.setSkin(key)
}

/**
 * 缩略图变量：浅 / 深两张底图、侧栏玻璃、示意条颜色与主色，布局由 CSS 画，
 * 避免每套皮肤维护一张截图。两档都传进去，由 `html.dark` 选择器切换，
 * 保证缩略图和真实应用后的观感一致（缩略图不再比实际效果更「素」）。
 */
function thumbStyle(skin: SkinDef): Record<string, string> {
  const isDefault = skin.key === 'default'
  return {
    '--skin-thumb-bg': skin.thumb,
    '--skin-thumb-bg-dark': skin.thumbDark,
    '--skin-thumb-side-light': skin.sidebarOverlayLight,
    '--skin-thumb-side-dark': skin.sidebarOverlayDark,
    '--skin-thumb-bar-light': isDefault
      ? 'rgba(255,255,255,.34)'
      : 'color-mix(in srgb, var(--skin-thumb-primary) 55%, rgba(40,60,85,.75))',
    '--skin-thumb-bar-dark': 'rgba(255,255,255,.34)',
    '--skin-thumb-primary': skin.primary
  }
}

defineExpose({ openPanel })
</script>

<style lang="scss" scoped>
.ms-skin-panel {
  display: flex;
  flex-direction: column;
  min-height: 100%;
  padding: 20px 20px 16px;
  color: var(--el-text-color-primary, #303133);
}

.ms-skin-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--el-border-color-lighter, #ebeef5);

  &__text h3 {
    margin: 0;
    font-size: 17px;
    font-weight: 600;
    line-height: 24px;
  }

  &__text p {
    margin: 4px 0 0;
    color: var(--el-text-color-secondary, #909399);
    font-size: 12px;
    line-height: 18px;
  }
}

.ms-skin-section {
  padding-top: 18px;

  &__head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
  }

  &__title {
    margin: 0;
    font-size: 14px;
    font-weight: 600;
    line-height: 20px;
  }

  &__hint {
    color: var(--el-text-color-secondary, #909399);
    font-size: 12px;
  }
}

.ms-mode-select {
  margin-top: 10px;

  :deep(.el-select) {
    width: 100%;
  }
}

.ms-skin-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 10px;
}

.ms-skin-card {
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-width: 0;
  padding: 0;
  border: none;
  background: transparent;
  text-align: center;
  cursor: pointer;
  font: inherit;
  color: inherit;

  &__name {
    font-size: 13px;
    font-weight: 600;
    line-height: 18px;
  }

  &:hover .ms-skin-thumb {
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.16);
  }

  &.is-active .ms-skin-thumb {
    border-color: var(--el-color-primary);
  }
}

.ms-skin-thumb {
  position: relative;
  display: block;
  aspect-ratio: 16 / 10;
  overflow: hidden;
  border: 2px solid transparent;
  /* 缩略图是整页的微缩：卡片是 md（8px），这里同档；药丸会把 16:10 的方块读成跑道形 */
  border-radius: var(--ms-radius-md);
  background-color: var(--el-fill-color-light, #f5f7fa);
  /* 与真实应用一致：照片原样铺满，不叠任何覆盖层 */
  background-image: var(--skin-thumb-bg);
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
  transition: border-color 0.2s, box-shadow 0.2s;

  &__side {
    position: absolute;
    inset: 0 auto 0 0;
    width: 34%;
    padding: 10px 7px;
    background: var(--skin-thumb-side-light);
    display: flex;
    flex-direction: column;
    gap: 5px;

    i {
      display: block;
      height: 4px;
      border-radius: var(--ms-radius-xs);
      background: var(--skin-thumb-bar-light);
    }

    i:nth-child(2) {
      width: 78%;
    }

    i:nth-child(3) {
      width: 56%;
    }
  }

  &__main {
    position: absolute;
    inset: 6px 6px 6px 40%;
    display: flex;
    flex-direction: column;
    gap: 5px;
    padding: 7px;
    border-radius: var(--ms-radius-sm);
    background: rgba(255, 255, 255, 0.93);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  }

  &__bar {
    display: block;
    width: 42%;
    height: 5px;
    border-radius: var(--ms-radius-xs);
    background: var(--skin-thumb-primary);
    opacity: 0.85;
  }

  &__card {
    display: block;
    height: 16px;
    border-radius: var(--ms-radius-sm);
    background: rgba(127, 127, 127, 0.12);

    &--short {
      height: 10px;
      width: 68%;
    }
  }

  &__check {
    position: absolute;
    right: 6px;
    top: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 20px;
    height: 20px;
    border-radius: var(--ms-radius-circle);
    background: var(--el-color-primary);
    color: #fff;
    font-size: 12px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.2);
  }
}

/* 暗色档：缩略图换用该皮肤自己的暗色图、深色卡片，与真实效果一致 */
:global(html.dark .ms-skin-thumb) {
  background-image: var(--skin-thumb-bg-dark);
}

:global(html.dark .ms-skin-thumb__side) {
  background: var(--skin-thumb-side-dark);
}

:global(html.dark .ms-skin-thumb__side i) {
  background: var(--skin-thumb-bar-dark);
}

:global(html.dark .ms-skin-thumb__main) {
  background: rgba(24, 24, 26, 0.9);
}

:global(html.dark .ms-skin-thumb__card) {
  background: rgba(255, 255, 255, 0.1);
}
</style>
