<template>
  <div class="app-container home ms-home">
    <!-- 欢迎块：只保留问候、系统名、当前版本与主题入口，不写项目介绍长文 -->
    <el-card shadow="hover" class="ms-block home-welcome">
      <div class="home-welcome__row">
        <div class="home-welcome__identity">
          <span class="home-welcome__mark"><img :src="brandMark" alt="" /></span>
          <div class="home-welcome__text">
            <p class="home-welcome__greet">{{ greeting }}，{{ displayName }}</p>
            <h1 id="home-title" class="home-welcome__title">欢迎使用慕斯</h1>
          </div>
        </div>
        <div class="home-welcome__actions">
          <button type="button" class="home-version" title="查看更新日志" @click="changelogOpen = true">
            当前版本 v{{ version }}
          </button>
          <el-button type="primary" round @click="openAppearance">
            <el-icon><Brush /></el-icon>
            <span>打开主题皮肤</span>
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 快捷入口：与操作指南同一套个人配置口径——候选池取当前用户可见的叶子菜单，
         入口是一排白色胶囊；个人配置只保存在当前浏览器并按用户主键隔离。 -->
    <el-card shadow="hover" class="ms-block home-shortcut">
      <template #header>
        <div class="ms-block__header">
          <span class="ms-block__title">快捷入口</span>
          <el-button link type="primary" @click="openConfig">
            <el-icon><Setting /></el-icon>
            <span>快捷入口配置</span>
          </el-button>
        </div>
      </template>
      <div v-if="!quickLinks.length" class="quickbar">
        <div class="ms-empty-box">{{ shortcutEmptyHint }}</div>
      </div>
      <div v-else class="quickbar">
        <div class="quickbar__list">
          <button v-for="item in quickLinks" :key="item.path" type="button" class="qb" @click="go(item.path)">
            <span class="qb__ic"><svg-icon :icon-class="item.icon" class="qb__icon" /></span>
            <span class="qb__tx">{{ item.title }}</span>
          </button>
        </div>
      </div>
    </el-card>

    <!-- 快捷入口配置弹窗 -->
    <el-dialog v-model="configVisible" title="快捷入口配置" width="680px" append-to-body>
      <div class="cfg-tip">
        从左侧点选加入、右侧拖动排序，最多 {{ SHORTCUT_MAX }} 个；
        <b>右侧每一行可直接改名称（留空 = 用菜单原名），只对当前工号在当前浏览器生效</b>。
        <b>全部移除后保存 = 首页不再显示快捷入口</b>；点「恢复默认」才回到系统推荐的默认入口（自定义名称一并清除）。
      </div>
      <div class="cfg-body">
        <div class="cfg-col">
          <div class="cfg-col__title">可选入口（{{ configAvailable.length }}）</div>
          <div class="cfg-scroll">
            <div v-if="!configAvailable.length" class="ms-empty-box">没有可添加的入口</div>
            <div v-for="opt in configAvailable" :key="opt.path" class="cfg-row cfg-row--pick" @click="addShortcut(opt)">
              <svg-icon :icon-class="opt.icon" class="cfg-row__icon" />
              <span class="cfg-row__title">{{ opt.title }}</span>
              <el-icon class="cfg-row__op"><Plus /></el-icon>
            </div>
          </div>
        </div>
        <div class="cfg-col">
          <div class="cfg-col__title">已选入口（{{ configSelected.length }}/{{ SHORTCUT_MAX }}）</div>
          <div class="cfg-scroll">
            <div v-if="!configSelected.length" class="ms-empty-box">未选择任何入口</div>
            <draggable v-else v-model="configSelected" item-key="path" :animation="150" class="cfg-drag">
              <template #item="{ element }">
                <div class="cfg-row">
                  <el-icon class="cfg-row__handle"><Rank /></el-icon>
                  <svg-icon :icon-class="element.icon" class="cfg-row__icon" />
                  <el-input
                    v-model="element.name"
                    class="cfg-row__name"
                    size="small"
                    :maxlength="SHORTCUT_NAME_MAX"
                    :placeholder="element.menuTitle"
                  />
                  <el-icon class="cfg-row__op" @click="removeShortcut(element)"><Close /></el-icon>
                </div>
              </template>
            </draggable>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="resetConfig">恢复默认</el-button>
        <el-button @click="configVisible = false">取消</el-button>
        <el-button type="primary" :disabled="!configDirty" @click="submitConfig">保 存</el-button>
      </template>
    </el-dialog>

    <MousseChangelog v-model="changelogOpen" />
  </div>
</template>

<script setup lang="ts">
import { computed, inject, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Brush, Close, Plus, Rank, Setting } from '@element-plus/icons-vue'
import draggable from 'vuedraggable/dist/vuedraggable.common'
import useUserStore from '@/store/modules/user'
import useSettingsStore from '@/store/modules/settings'
import usePermissionStore from '@/store/modules/permission'
import { getSkin } from '@/config/skins'
import MousseChangelog from '@/components/MousseChangelog/index.vue'
import defaultSettings from '@/settings'
import { formatPersonName } from '@/utils/person'
import {
  SHORTCUT_MAX,
  SHORTCUT_NAME_MAX,
  clearStoredShortcut,
  collectShortcutOptions,
  readStoredShortcut,
  resolveShortcutItems,
  shortcutStorageKey,
  toShortcutPayload,
  writeStoredShortcut,
  type ShortcutDisplay,
  type ShortcutEntry,
  type ShortcutOption
} from '@/utils/shortcut'

const router = useRouter()
const userStore = useUserStore()
const settingsStore = useSettingsStore()
const permissionStore = usePermissionStore()
const version = defaultSettings.version
const brandMark = computed(() => getSkin(settingsStore.skin).mark)
const changelogOpen = ref(false)

/** 布局层通过 provide 提供的皮肤抽屉入口；单独挂载首页组件时静默降级。 */
const openSkin = inject<(() => void) | undefined>('openSkin', undefined)
function openAppearance(): void {
  openSkin?.()
}

const displayName = computed(() => formatPersonName(userStore.nickName, userStore.name, '朋友'))
const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

/* ── 快捷入口：候选池 + 本机个人配置 ── */
const storageKey = computed(() => shortcutStorageKey(userStore.id || userStore.name))
const shortcutOptions = computed(() => collectShortcutOptions(permissionStore.defaultRoutes))
const shortcutSaved = ref<ShortcutEntry[] | null>(null)

function loadShortcut(): void {
  shortcutSaved.value = readStoredShortcut(storageKey.value)
}

watch(storageKey, loadShortcut, { immediate: true })

const quickLinks = computed<ShortcutDisplay[]>(() => resolveShortcutItems(shortcutSaved.value, shortcutOptions.value))

const shortcutEmptyHint = computed(() => {
  if (!shortcutOptions.value.length) return '暂无可添加的快捷入口'
  if (shortcutSaved.value !== null) return '已清空快捷入口，点右上角「快捷入口配置」添加'
  return '暂无快捷入口，点右上角「快捷入口配置」添加'
})

function go(path: string): void {
  router.push(path)
}

/* ── 配置弹窗 ── */
const configVisible = ref(false)
const configSelected = ref<ShortcutDisplay[]>([])
const configLoadedSnapshot = ref('')

const configAvailable = computed<ShortcutOption[]>(() =>
  shortcutOptions.value.filter((o) => !configSelected.value.some((s) => s.path === o.path))
)

const configDirty = computed(
  () => configLoadedSnapshot.value !== '' && JSON.stringify(toShortcutPayload(configSelected.value)) !== configLoadedSnapshot.value
)

function markConfigLoaded(): void {
  configLoadedSnapshot.value = JSON.stringify(toShortcutPayload(configSelected.value))
}

function openConfig(): void {
  // 逐条浅拷贝：弹窗里的改名与排序要等保存后才影响首页
  configSelected.value = quickLinks.value.map((s) => ({ ...s }))
  markConfigLoaded()
  configVisible.value = true
}

function addShortcut(opt: ShortcutOption): void {
  if (configSelected.value.length >= SHORTCUT_MAX) {
    ElMessage.warning(`最多只能配置 ${SHORTCUT_MAX} 个快捷入口`)
    return
  }
  configSelected.value.push({ ...opt, menuTitle: opt.title, name: '' })
}

function removeShortcut(opt: ShortcutOption): void {
  configSelected.value = configSelected.value.filter((s) => s.path !== opt.path)
}

function submitConfig(): void {
  const items = toShortcutPayload(configSelected.value)
  if (!writeStoredShortcut(storageKey.value, items)) {
    ElMessage.error('浏览器存储不可用，无法保存快捷入口')
    return
  }
  shortcutSaved.value = items
  markConfigLoaded()
  configVisible.value = false
  ElMessage.success(items.length ? '快捷入口已保存' : '已清空快捷入口')
}

function resetConfig(): void {
  ElMessageBox.confirm('恢复默认会清空本机保存的自定义配置（含自定义名称），回到系统推荐的默认入口。是否继续？', '提示', { type: 'warning' })
    .then(() => {
      clearStoredShortcut(storageKey.value)
      shortcutSaved.value = null
      // 弹窗内立刻切成默认，让用户当场看到恢复成什么
      configSelected.value = resolveShortcutItems(null, shortcutOptions.value).map((s) => ({ ...s }))
      markConfigLoaded()
      ElMessage.success('已恢复默认')
    })
    .catch(() => {})
}
</script>

<style lang="scss" scoped>
/* 首页卡片统一间距，与操作指南一致使用 4 / 8 / 16 / 24 间距档 */
.ms-home {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 1440px;
  margin: 0 auto;
  box-sizing: border-box;
  overflow-x: hidden;
}

.ms-block {
  border-radius: var(--ms-radius-md);
}

.ms-block :deep(.el-card__header) {
  padding: 14px 22px;
}

.ms-block :deep(.el-card__body) {
  padding: 18px 22px;
}

.ms-block__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.ms-block__header :deep(.el-button + .el-button) {
  margin-left: 0;
}

.ms-block__title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
}

.ms-block__title::before {
  content: '';
  width: 3px;
  height: 16px;
  border-radius: var(--ms-radius-xs);
  background: var(--el-color-primary);
}

/* ------------------------------ 欢迎块 ------------------------------ */
.home-welcome :deep(.el-card__body) {
  padding: 18px 22px;
}

.home-welcome__row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px 20px;
}

.home-welcome__identity {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.home-welcome__mark {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
}

.home-welcome__mark img {
  display: block;
  width: 100%;
  height: 100%;
}

.home-welcome__greet {
  margin: 0 0 2px;
  font-size: 13px;
  color: var(--el-color-primary);
}

.home-welcome__title {
  margin: 0;
  font-size: var(--ms-text-lg);
  font-weight: var(--ms-weight-semibold);
  line-height: var(--ms-leading-tight);
  color: var(--el-text-color-primary);
}

.home-welcome__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
}

.home-version {
  height: 32px;
  padding: 0 14px;
  border: 1px solid var(--el-border-color);
  border-radius: var(--ms-radius-pill);
  background: var(--el-bg-color);
  color: var(--el-text-color-regular);
  font: inherit;
  font-size: 13px;
  cursor: pointer;
  transition: background-color var(--el-transition-duration), border-color var(--el-transition-duration);

  &:hover {
    background: var(--el-color-primary-light-9);
    border-color: var(--el-color-primary-light-5);
  }

  &:focus-visible {
    outline: 2px solid var(--el-color-primary);
    outline-offset: 2px;
  }
}

/* ------------------------------ 快捷入口：一排白色胶囊 ------------------------------ */
.quickbar {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  min-height: 32px;
  animation: home-fade-in var(--ms-duration) var(--ms-ease) both;
}

.quickbar__list {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  min-width: 0;
}

.quickbar .ms-empty-box {
  padding: 0;
}

.qb {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 32px;
  padding: 0 16px;
  background: var(--el-bg-color);
  border: 1px solid var(--el-border-color);
  border-radius: var(--ms-radius-sm);
  color: var(--el-text-color-primary);
  font-size: 14px;
  font-family: inherit;
  cursor: pointer;
  transition: background-color var(--el-transition-duration), border-color var(--el-transition-duration);
}

/* 悬停才出现主色：浅主色底 + 同档描边，文字与图标保持常态色 */
.qb:hover {
  background: var(--el-color-primary-light-9);
  border-color: var(--el-color-primary-light-5);
}

.qb:focus-visible {
  outline: 2px solid var(--el-color-primary);
  outline-offset: 2px;
}

/* 图标位只留 18px 字形，不画灰色底块；颜色继承胶囊文字色 */
.qb__ic {
  display: grid;
  place-items: center;
  width: 18px;
  height: 18px;
  font-size: 12px;
  flex: none;
}

.qb__tx {
  max-width: 160px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

@keyframes home-fade-in {
  from {
    opacity: 0;
  }

  to {
    opacity: 1;
  }
}

@media (prefers-reduced-motion: reduce) {
  .quickbar {
    animation: none;
  }
}

/* ------------------------------ 配置弹窗 ------------------------------ */
.cfg-tip {
  margin-bottom: 12px;
  padding: 8px 12px;
  background: var(--el-fill-color-light);
  border-radius: var(--ms-radius-sm);
  font-size: 14px;
  line-height: 1.6;
  color: var(--el-text-color-regular);
}

.cfg-body {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.cfg-col__title {
  margin-bottom: 8px;
  font-size: 14px;
  color: var(--el-text-color-secondary);
}

.cfg-scroll {
  height: 300px;
  overflow-y: auto;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-sm);
  padding: 4px;
}

.cfg-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  border-radius: var(--ms-radius-sm);
}

.cfg-row--pick {
  cursor: pointer;
}

.cfg-row--pick:hover {
  background: var(--el-fill-color-light);
  color: var(--el-color-primary);
}

.cfg-row__handle {
  cursor: move;
  color: var(--el-text-color-placeholder);
}

.cfg-row__icon {
  font-size: 16px;
  flex: none;
}

.cfg-row__title {
  flex: 1;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.cfg-row__name {
  flex: 1;
  min-width: 0;
}

.cfg-row__op {
  cursor: pointer;
  color: var(--el-text-color-secondary);
}

.cfg-row__op:hover {
  color: var(--el-color-primary);
}

@media (max-width: 700px) {
  .cfg-body {
    grid-template-columns: 1fr;
  }
}
</style>
