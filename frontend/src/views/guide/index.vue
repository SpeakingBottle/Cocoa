<template>
  <div ref="rootRef" class="ms-guide">
    <!-- 独立页头：本页不套系统 Layout（没有侧边栏 / 顶部导航 / 标签页），页头只保留
         「身份 / 检索 / 回系统」三件事。检索匹配章标题、节标题、适用角色、入口与正文，
         命中后目录与正文同步收窄，避免用户在十几章里逐条翻。 -->
    <header class="guide-topbar">
      <div class="guide-topbar__brand">
        <el-icon><Memo /></el-icon>
        <span class="guide-topbar__title">操作指南</span>
        <span class="guide-topbar__sub">慕斯后台管理模板</span>
      </div>
      <div class="guide-topbar__tools">
        <el-input
          v-model="keyword"
          class="guide-search"
          placeholder="搜索功能或关键词，如 皮肤、快捷入口、工单"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button text @click="backToSystem">返回系统</el-button>
      </div>
    </header>

    <div class="guide-container">
      <p class="guide-hint">
        按模块查阅系统操作步骤。看不到某个按钮时，先确认当前账号的角色与菜单权限。
      </p>

      <!-- 窄窗口把目录收成可折叠按钮：正文优先，目录按需展开 -->
      <button type="button" class="guide-nav-toggle" @click="navOpen = !navOpen">
        <el-icon><Expand v-if="!navOpen" /><Fold v-else /></el-icon>
        <span>目录{{ navOpen ? '收起' : '展开' }}</span>
        <span v-if="keyword.trim()" class="guide-nav-toggle__count">{{ resultCount }} 节匹配</span>
      </button>

      <div class="guide-body">
        <!-- 左侧目录：章为分组、节为锚点；当前阅读位置随滚动高亮 -->
        <aside class="guide-nav" :class="{ 'is-open': navOpen }" aria-label="目录">
          <div class="guide-nav__title">
            目录
            <span v-if="keyword.trim()" class="guide-nav__count">{{ resultCount }} 节匹配</span>
          </div>
          <nav>
            <div v-for="chapter in filteredChapters" :key="chapter.id" class="guide-nav__chapter">
              <button type="button" class="guide-nav__chapter-title" @click="goTo(chapter.items[0].id)">
                {{ chapter.title }}
              </button>
              <button
                v-for="item in chapter.items"
                :key="item.id"
                type="button"
                class="guide-nav__item"
                :class="{ active: activeId === item.id }"
                @click="goTo(item.id)"
              >
                {{ item.title }}
              </button>
            </div>
          </nav>
          <p v-if="!filteredChapters.length" class="guide-nav__empty">没有匹配的条目</p>
        </aside>

        <!-- 右侧正文：每节一个锚点，利于目录定位与浏览器回退 -->
        <main class="guide-content">
          <template v-if="filteredChapters.length">
            <section v-for="chapter in filteredChapters" :key="chapter.id" class="guide-chapter">
              <h2 :id="anchor(chapterIdOf(chapter))" class="guide-chapter__title">{{ chapter.title }}</h2>
              <p v-if="chapter.intro && !keyword.trim()" class="guide-chapter__intro">{{ chapter.intro }}</p>
              <article
                v-for="item in chapter.items"
                :id="anchor(item.id)"
                :key="item.id"
                class="guide-item"
              >
                <h3 class="guide-item__title">
                  <span>{{ item.title }}</span>
                  <span v-if="item.roles" class="guide-item__roles">{{ item.roles }}</span>
                </h3>
                <template v-for="(block, index) in item.blocks" :key="index">
                  <div v-if="block.type === 'entry'" class="guide-entry">
                    <el-icon><LocationFilled /></el-icon>
                    <span>{{ block.text }}</span>
                  </div>
                  <ol v-else-if="block.type === 'steps'" class="guide-steps">
                    <li v-for="(step, si) in block.items" :key="si">{{ step }}</li>
                  </ol>
                  <ul v-else-if="block.type === 'notes'" class="guide-notes">
                    <li v-for="(note, ni) in block.items" :key="ni">{{ note }}</li>
                  </ul>
                  <p v-else class="guide-text">{{ block.text }}</p>
                </template>
              </article>
            </section>
          </template>
          <MousseEmpty v-else description="没有找到相关内容，换个关键词试试" />

        </main>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { guideChapters, type GuideChapter, type GuideItem } from './content'

defineOptions({ name: 'MousseGuide' })

const router = useRouter()
const rootRef = ref<HTMLElement>()
const keyword = ref('')
const navOpen = ref(false)
/** 当前阅读位置的节 id，用于目录高亮 */
const activeId = ref('')

const ANCHOR_PREFIX = 'guide-'
const anchor = (id: string) => `${ANCHOR_PREFIX}${id}`

/** 章标题的锚点：章 id 与节 id 分属两个命名空间，避免撞名 */
const chapterIdOf = (chapter: GuideChapter) => `chapter-${chapter.id}`

/**
 * 回系统：本页由系统图标以新标签页打开（window.opener 存在）时直接关掉，回到原来那一页；
 * 用户直接输入 /guide 打开时没有来源页，关窗口会变成空白页，改为进首页。
 */
function backToSystem(): void {
  if (window.opener && !window.opener.closed) {
    window.close()
    return
  }
  router.push('/index')
}

/* ---------------- 检索 ---------------- */

/** 把一节拼成可检索文本：标题、角色、各块的正文与条目 */
function itemHaystack(item: GuideItem): string {
  const blocks = item.blocks
    .map((block) => [block.text ?? '', ...(block.items ?? [])].join(' '))
    .join(' ')
  return `${item.title} ${item.roles ?? ''} ${blocks}`
}

const filteredChapters = computed<GuideChapter[]>(() => {
  const kw = keyword.value.trim().toLowerCase()
  if (!kw) return guideChapters
  const result: GuideChapter[] = []
  for (const chapter of guideChapters) {
    // 章标题命中时整章保留（用户想找的可能是这一整块内容）；否则逐节匹配
    const chapterHit = `${chapter.title} ${chapter.intro ?? ''}`.toLowerCase().includes(kw)
    const items = chapterHit
      ? chapter.items
      : chapter.items.filter((item) => itemHaystack(item).toLowerCase().includes(kw))
    if (items.length) result.push({ ...chapter, items })
  }
  return result
})

const resultCount = computed(() =>
  filteredChapters.value.reduce((total, chapter) => total + chapter.items.length, 0))

/* ---------------- 目录定位与滚动高亮 ---------------- */

/** 当前可见的节 id 顺序（检索后只关心仍在页面上的节） */
const visibleIds = computed(() => filteredChapters.value.flatMap((chapter) => chapter.items.map((item) => item.id)))

/**
 * 找到实际滚动容器：独立整页由 window 滚动；若日后重新套进带固定头的容器，
 * 逐级向上找第一个纵向可滚动且内容超出的祖先，找不到就退回 window。
 */
function resolveScrollTarget(el?: HTMLElement | null): HTMLElement | Window {
  let node = el?.parentElement ?? null
  while (node) {
    const style = window.getComputedStyle(node)
    if (/(auto|scroll)/.test(style.overflowY) && node.scrollHeight > node.clientHeight + 1) {
      return node
    }
    node = node.parentElement
  }
  return window
}

/** 距容器顶部多少像素内算「已滚过」——页头约 56px + 节标题行高，让高亮随标题到达即切换 */
const ACTIVE_OFFSET = 128

function updateActive(): void {
  const ids = visibleIds.value
  if (!ids.length) {
    activeId.value = ''
    return
  }
  let current = ids[0]
  for (const id of ids) {
    const el = document.getElementById(anchor(id))
    if (!el) continue
    // 取「最后一个已经滚过阈值」的节；后面的都还没到，直接停
    if (el.getBoundingClientRect().top <= ACTIVE_OFFSET) current = id
    else break
  }
  activeId.value = current
}

let scrollTarget: HTMLElement | Window | null = null
let raf = 0

function onScroll(): void {
  if (raf) return
  raf = window.requestAnimationFrame(() => {
    raf = 0
    updateActive()
  })
}

function bindScroll(): void {
  unbindScroll()
  scrollTarget = resolveScrollTarget(rootRef.value)
  scrollTarget.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('resize', onScroll)
  updateActive()
}

function unbindScroll(): void {
  if (scrollTarget) scrollTarget.removeEventListener('scroll', onScroll)
  if (raf) {
    window.cancelAnimationFrame(raf)
    raf = 0
  }
  window.removeEventListener('resize', onScroll)
  scrollTarget = null
}

function goTo(id: string): void {
  const el = document.getElementById(anchor(id))
  if (!el) return
  el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  activeId.value = id
  // 窄窗口目录是浮层式展开，选中后收起，避免挡住正文
  if (window.innerWidth <= 900) navOpen.value = false
}

// 检索结果变化后，页面高度与可见节都变了，重新计算一次高亮
watch(filteredChapters, () => {
  nextTick(updateActive)
})

/** 操作指南是独立整页（不套 Layout），路由守卫虽把 settingsStore.title 设为「操作指南」，
 *  但 dynamicTitle 默认关闭，document.title 仍是系统名；本页显式固定标签页标题并在卸载时恢复。 */
const previousTitle = document.title
onMounted(() => {
  document.title = '操作指南'
  bindScroll()
})
onUnmounted(() => {
  document.title = previousTitle
})
onUnmounted(unbindScroll)
</script>

<style lang="scss" scoped>
/* 独立整页：不套系统 Layout，自己铺满视口；颜色一律走 Element Plus 变量，深浅主题自动跟随 */
.ms-guide {
  min-height: 100vh;
  background: var(--el-bg-color-page);
}

/* ---------------- 页头 ---------------- */

.guide-topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  height: 56px;
  padding: 0 24px;
  background: var(--el-bg-color);
  border-bottom: 1px solid var(--el-border-color-lighter);

  &__brand {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
    color: var(--el-color-primary);

    .el-icon {
      font-size: 20px;
    }
  }

  &__title {
    font-size: 16px;
    font-weight: 600;
    color: var(--el-text-color-primary);
    white-space: nowrap;
  }

  &__sub {
    font-size: 12px;
    color: var(--el-text-color-secondary);
    white-space: nowrap;
  }

  &__tools {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }
}

.guide-search {
  width: 300px;
  max-width: 100%;
}

/* ---------------- 版心与两栏 ---------------- */

.guide-container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 16px 24px 48px;
}

.guide-hint {
  margin: 0 0 12px;
  font-size: 13px;
  line-height: 1.7;
  color: var(--el-text-color-secondary);
}

.guide-nav-toggle {
  display: none;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  padding: 6px 12px;
  font-size: 13px;
  color: var(--el-text-color-regular);
  background: var(--el-fill-color-lighter);
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-sm);
  cursor: pointer;

  &__count {
    color: var(--el-color-primary);
  }
}

.guide-body {
  display: flex;
  align-items: flex-start;
  gap: 24px;
}

.guide-nav {
  position: sticky;
  /* 页头 56px + 16px 间距 */
  top: 72px;
  flex: 0 0 232px;
  width: 232px;
  max-height: calc(100vh - 88px);
  overflow-y: auto;
  padding: 10px 10px 12px;
  background: var(--el-bg-color);
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-md);

  &__title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 2px 6px 8px;
    font-size: 13px;
    font-weight: 600;
    color: var(--el-text-color-primary);
  }

  &__count {
    font-size: 12px;
    font-weight: 400;
    color: var(--el-color-primary);
  }

  &__chapter + &__chapter {
    margin-top: 2px;
  }

  &__chapter-title {
    display: block;
    width: 100%;
    padding: 8px 6px 4px;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.5;
    color: var(--el-text-color-primary);
    text-align: left;
    cursor: pointer;
    background: transparent;
    border: 0;
  }

  &__item {
    display: block;
    width: 100%;
    padding: 5px 6px 5px 16px;
    font-size: 12px;
    line-height: 1.5;
    color: var(--el-text-color-regular);
    text-align: left;
    cursor: pointer;
    background: transparent;
    border: 0;
    border-radius: var(--ms-radius-sm);
    transition: background 0.2s, color 0.2s;

    &:hover {
      background: var(--el-fill-color-light);
    }

    &.active {
      font-weight: 500;
      color: var(--el-color-primary);
      background: var(--el-color-primary-light-9);
    }
  }

  &__empty {
    margin: 8px 6px;
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }
}

.guide-content {
  flex: 1;
  min-width: 0;
}

.guide-chapter {
  &__title {
    margin: 20px 0 10px;
    padding-bottom: 8px;
    font-size: 16px;
    font-weight: 600;
    color: var(--el-text-color-primary);
    border-bottom: 1px solid var(--el-border-color-lighter);
    scroll-margin-top: 72px;
  }

  &:first-child &__title {
    margin-top: 4px;
  }

  &__intro {
    margin: 0 0 12px;
    font-size: 13px;
    line-height: 1.7;
    color: var(--el-text-color-secondary);
  }
}

.guide-item {
  padding: 2px 0 14px;
  /* 目录锚点定位时让出吸顶页头的高度 */
  scroll-margin-top: 72px;

  &__title {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin: 10px 0 8px;
    font-size: 15px;
    font-weight: 600;
    color: var(--el-text-color-primary);
  }

  &__roles {
    padding: 1px 8px;
    font-size: 11px;
    font-weight: 400;
    line-height: 18px;
    color: var(--el-color-primary);
    background: var(--el-color-primary-light-9);
    border-radius: var(--ms-radius-pill);
  }
}

.guide-entry {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  margin-bottom: 8px;
  padding: 6px 10px;
  font-size: 13px;
  line-height: 1.7;
  color: var(--el-text-color-regular);
  background: var(--el-fill-color-lighter);
  border-left: 3px solid var(--el-color-primary-light-5);
  border-radius: var(--ms-radius-sm);

  .el-icon {
    margin-top: 3px;
    color: var(--el-color-primary);
  }
}

.guide-steps {
  margin: 0 0 8px;
  padding-left: 20px;
  font-size: 13px;
  line-height: 1.8;
  color: var(--el-text-color-regular);
}

.guide-notes {
  margin: 0 0 8px;
  padding-left: 18px;
  font-size: 13px;
  line-height: 1.8;
  color: var(--el-text-color-regular);
  list-style: none;

  li {
    position: relative;

    &::before {
      content: '';
      position: absolute;
      top: 10px;
      left: -12px;
      width: 5px;
      height: 5px;
      background: var(--el-color-primary-light-5);
      border-radius: var(--ms-radius-circle);
    }
  }
}

.guide-text {
  margin: 0 0 8px;
  font-size: 13px;
  line-height: 1.8;
  color: var(--el-text-color-regular);
}

/* 窄窗口：页头换行、目录改为可折叠，正文占满宽度 */
@media (max-width: 900px) {
  .guide-topbar {
    height: auto;
    padding: 10px 16px;
    flex-wrap: wrap;
    row-gap: 8px;

    &__sub {
      display: none;
    }

    &__tools {
      flex: 1 1 100%;
    }
  }

  .guide-search {
    flex: 1;
    width: auto;
  }

  .guide-container {
    padding: 12px 16px 32px;
  }

  /* 窄窗口页头换行后更高（约 82px），锚点让位随之加大，避免节标题被吸顶页头盖住 */
  .guide-chapter__title,
  .guide-item {
    scroll-margin-top: 96px;
  }

  .guide-nav-toggle {
    display: inline-flex;
  }

  .guide-body {
    display: block;
  }

  .guide-nav {
    display: none;
    position: static;
    width: auto;
    max-height: none;
    margin-bottom: 12px;

    &.is-open {
      display: block;
    }
  }
}
</style>
