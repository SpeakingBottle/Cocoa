<template>
  <div class="app-container ms-home">
    <!-- 欢迎横幅：原创分层奶油波纹 + 品牌标识，不请求任何业务统计接口 -->
    <section class="hero-card" aria-labelledby="home-title">
      <div class="hero-card__content">
        <p class="hero-card__greet">{{ greeting }}，{{ displayName }}</p>
        <h1 id="home-title" class="hero-card__title">欢迎使用慕斯</h1>
        <p class="hero-card__lead">基于若依前后端分离版打磨的通用后台管理模板</p>
        <p class="hero-card__desc">保留成熟的原生后台能力，重新梳理品牌、皮肤与明暗体验，并用一个克制的示例工单演示流程和角色数据范围。</p>
        <div class="hero-card__actions">
          <el-button type="primary" round @click="openAppearance">
            <el-icon><Brush /></el-icon>
            <span>打开主题皮肤</span>
          </el-button>
          <button type="button" class="version-chip" title="查看更新日志" @click="changelogOpen = true">
            <span class="version-chip__dot" aria-hidden="true" />
            当前版本 v{{ version }}
          </button>
        </div>
      </div>

      <div class="hero-card__art" aria-hidden="true">
        <svg class="hero-waves" viewBox="0 0 420 260" preserveAspectRatio="none">
          <path d="M-20 88 C80 18 156 34 222 92 C288 150 346 154 440 62 L440 140 C348 216 274 218 198 164 C130 114 66 112 -20 176Z" fill="currentColor" opacity=".16" />
          <path d="M-20 168 C72 110 144 118 206 166 C278 220 348 224 440 144 L440 206 C346 276 264 260 194 214 C130 172 70 174 -20 238Z" fill="currentColor" opacity=".12" />
          <path d="M-20 232 C74 190 130 192 192 236 C248 276 322 270 440 210 L440 280 L-20 280Z" fill="currentColor" opacity=".08" />
          <g fill="#B4587A">
            <circle cx="88" cy="52" r="6" opacity=".55" />
            <circle cx="116" cy="72" r="3" opacity=".42" />
            <circle cx="338" cy="74" r="8" opacity=".45" />
            <circle cx="368" cy="112" r="3.5" opacity=".36" />
            <circle cx="52" cy="156" r="3" opacity=".4" />
          </g>
          <g fill="none" stroke="#B4587A" opacity=".2">
            <circle cx="330" cy="44" r="24" stroke-width="1.4" />
            <circle cx="364" cy="58" r="10" stroke-width="1.2" />
            <circle cx="62" cy="94" r="16" stroke-width="1.2" />
          </g>
        </svg>
        <div class="hero-card__logo">
          <img :src="brandMark" alt="" />
        </div>
      </div>
    </section>

    <!-- 快速入口：遍历当前已注册的可访问路由，不硬编码权限判断 -->
    <section class="home-section" aria-labelledby="quick-title">
      <div class="section-head">
        <div>
          <h2 id="quick-title">快速入口</h2>
          <p>仅展示当前账号可访问的页面</p>
        </div>
      </div>
      <div v-if="quickLinks.length" class="quick-grid">
        <router-link v-for="item in quickLinks" :key="item.path" :to="item.path" class="quick-card">
          <span class="quick-card__icon" :style="{ '--quick-accent': item.accent }">
            <svg-icon :icon-class="item.icon" />
          </span>
          <span class="quick-card__text">
            <strong>{{ item.title }}</strong>
            <small>{{ item.desc }}</small>
          </span>
          <el-icon class="quick-card__arrow"><ArrowRight /></el-icon>
        </router-link>
      </div>
      <div v-else class="quick-empty">当前账号暂无可直达的常用入口，可从左侧菜单继续浏览。</div>
    </section>

    <!-- 模板特性：静态文案，不加载外部资源 -->
    <section class="home-section" aria-labelledby="feature-title">
      <div class="section-head">
        <div>
          <h2 id="feature-title">模板特性</h2>
          <p>慕斯在原生后台之上补充的三件事</p>
        </div>
      </div>
      <div class="feature-grid">
        <article v-for="feature in features" :key="feature.title" class="feature-card">
          <span class="feature-card__icon">
            <el-icon><component :is="feature.icon" /></el-icon>
          </span>
          <h3>{{ feature.title }}</h3>
          <p>{{ feature.desc }}</p>
          <div class="feature-card__tags">
            <el-tag v-for="tag in feature.tags" :key="tag" size="small" effect="plain" round>{{ tag }}</el-tag>
          </div>
        </article>
      </div>
    </section>

    <MousseChangelog v-model="changelogOpen" />
  </div>
</template>

<script setup lang="ts">
import { computed, inject, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Brush, Grid, MagicStick, Tickets } from '@element-plus/icons-vue'
import type { Component } from 'vue'
import useUserStore from '@/store/modules/user'
import useSettingsStore from '@/store/modules/settings'
import { getSkin } from '@/config/skins'
import MousseChangelog from '@/components/MousseChangelog/index.vue'
import defaultSettings from '@/settings'

interface QuickLink {
  path: string
  title: string
  desc: string
  icon: string
  accent: string
}

interface Feature {
  title: string
  desc: string
  icon: Component
  tags: string[]
}

const router = useRouter()
const userStore = useUserStore()
const settingsStore = useSettingsStore()
const version = defaultSettings.version
const brandMark = computed(() => getSkin(settingsStore.skin).mark)
const changelogOpen = ref(false)

/** 布局层通过 provide 提供的皮肤抽屉入口；单独挂载首页组件时静默降级。 */
const openSkin = inject<(() => void) | undefined>('openSkin', undefined)
function openAppearance(): void {
  openSkin?.()
}

const displayName = computed(() => userStore.nickName || userStore.name || '朋友')
const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const CANDIDATE_LINKS: QuickLink[] = [
  { path: '/demo/ticket', title: '示例工单', desc: '提交、受理、驳回与完成的流程示范', icon: 'form', accent: '#B4587A' },
  { path: '/system/user', title: '用户管理', desc: '维护账号、所属部门与角色', icon: 'user', accent: '#3275A3' },
  { path: '/system/role', title: '角色管理', desc: '配置菜单权限与数据范围', icon: 'peoples', accent: '#467A55' },
  { path: '/system/menu', title: '菜单管理', desc: '维护目录、菜单与按钮权限', icon: 'tree-table', accent: '#A65F32' }
]

/**
 * 快捷入口来自权限过滤后的真实路由表：没有被守卫 addRoute 的菜单不会出现在这里。
 * 读取 route.fullPath 让登录后动态路由注册完成时重新计算。
 */
const quickLinks = computed<QuickLink[]>(() => {
  void router.currentRoute.value.fullPath
  const registered = new Set(router.getRoutes().map((item) => item.path))
  return CANDIDATE_LINKS.filter((item) => registered.has(item.path))
})

const features: Feature[] = [
  {
    title: '多皮肤与明暗',
    desc: '原味沿用原生蓝，另有香草奶油、抹茶、莓果、海盐四套亮暗成对的风味皮肤；外观支持跟随系统、浅色与深色。',
    icon: MagicStick,
    tags: ['五套皮肤', '亮暗成对', '三态外观']
  },
  {
    title: '通用后台能力',
    desc: '用户、角色、菜单、部门、字典、公告与监控均保留若依原生能力，并补齐公告已读、锁屏、更新日志与通用组件。',
    icon: Grid,
    tags: ['原生管理', '公告已读', '响应式布局']
  },
  {
    title: '示例工单流程',
    desc: '独立业务模块示范：待受理、处理中与三个终态清晰可查，主管、处理人、申请人各有不同的按钮权限与数据范围。',
    icon: Tickets,
    tags: ['状态机', '角色数据范围', '独立模块']
  }
]
</script>

<style lang="scss" scoped>
.ms-home {
  --home-card-shadow: var(--ms-skin-card-shadow, 0 1px 2px rgba(16, 40, 80, 0.04), 0 8px 22px rgba(16, 40, 80, 0.06));
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 1440px;
  margin: 0 auto;
  padding: 20px;
  box-sizing: border-box;
}

/* ------------------------------ 欢迎横幅 ------------------------------ */
.hero-card {
  position: relative;
  display: flex;
  align-items: stretch;
  min-height: 248px;
  overflow: hidden;
  border-radius: var(--ms-radius-lg);
  border: 1px solid color-mix(in srgb, var(--el-color-primary) 14%, var(--el-border-color-lighter));
  background:
    radial-gradient(58% 120% at 92% 8%, color-mix(in srgb, var(--el-color-primary) 16%, transparent), transparent 70%),
    linear-gradient(128deg, var(--el-bg-color) 0%, color-mix(in srgb, #FFF3E2 58%, var(--el-bg-color)) 52%, color-mix(in srgb, var(--el-color-primary) 17%, var(--el-bg-color)) 100%);
  box-shadow: var(--home-card-shadow);
  color: var(--el-text-color-primary);
}

html.dark .hero-card {
  background:
    radial-gradient(58% 120% at 92% 8%, color-mix(in srgb, var(--el-color-primary) 20%, transparent), transparent 70%),
    linear-gradient(128deg, var(--el-bg-color) 0%, color-mix(in srgb, var(--el-color-primary) 9%, var(--el-bg-color)) 100%);
}

.hero-card__content {
  position: relative;
  z-index: 2;
  flex: 1 1 auto;
  max-width: 760px;
  padding: 34px 36px 32px;
}

.hero-card__greet {
  margin: 0 0 8px;
  font-size: 13px;
  font-weight: 500;
  letter-spacing: 0.04em;
  color: var(--el-color-primary);
}

.hero-card__title {
  margin: 0;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', 'SimSun', serif;
  font-size: clamp(28px, 3vw, 38px);
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: 0.04em;
  color: var(--el-text-color-primary);
}

.hero-card__lead {
  margin: 12px 0 0;
  font-size: 16px;
  font-weight: 500;
  line-height: 1.6;
  color: var(--el-text-color-primary);
}

.hero-card__desc {
  max-width: 640px;
  margin: 8px 0 0;
  font-size: 13px;
  line-height: 1.8;
  color: var(--el-text-color-regular);
}

.hero-card__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-top: 22px;
}

.version-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 32px;
  padding: 0 13px;
  border: 1px solid var(--el-border-color);
  border-radius: var(--ms-radius-pill);
  background: color-mix(in srgb, var(--el-bg-color) 72%, transparent);
  color: var(--el-text-color-regular);
  font: inherit;
  font-size: 12px;
  cursor: pointer;
  transition: border-color 0.2s, color 0.2s;

  &:hover,
  &:focus-visible {
    border-color: var(--el-color-primary);
    color: var(--el-color-primary);
    outline: none;
  }

  &__dot {
    width: 6px;
    height: 6px;
    border-radius: var(--ms-radius-circle);
    background: #B4587A;
  }
}

.hero-card__art {
  position: relative;
  flex: 0 0 38%;
  min-width: 260px;
  color: var(--el-color-primary);
}

.hero-waves {
  position: absolute;
  inset: auto 0 0 0;
  width: 100%;
  height: 88%;
  display: block;
}

.hero-card__logo {
  position: absolute;
  right: clamp(24px, 7%, 76px);
  top: 50%;
  width: 124px;
  height: 124px;
  transform: translateY(-54%) rotate(4deg);
  border-radius: 30px;
  overflow: hidden;
  box-shadow: 0 22px 44px rgba(132, 75, 47, 0.24), 0 4px 10px rgba(132, 75, 47, 0.12);
  animation: ms-home-float 6s ease-in-out infinite;

  img {
    display: block;
    width: 100%;
    height: 100%;
  }
}

@keyframes ms-home-float {
  0%,
  100% {
    transform: translateY(-54%) rotate(4deg);
  }
  50% {
    transform: translateY(-59%) rotate(-1deg);
  }
}

/* ------------------------------ 公共小节 ------------------------------ */
.home-section {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;

  h2 {
    margin: 0;
    font-size: 17px;
    font-weight: 600;
    line-height: 1.4;
    color: var(--el-text-color-primary);
  }

  p {
    margin: 3px 0 0;
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }
}

/* ------------------------------ 快速入口 ------------------------------ */
.quick-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(255px, 1fr));
  gap: 14px;
}

.quick-card {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
  padding: 18px 16px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-md);
  background: var(--el-bg-color);
  box-shadow: var(--home-card-shadow);
  color: var(--el-text-color-primary);
  text-decoration: none;
  transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;

  &:hover,
  &:focus-visible {
    transform: translateY(-2px);
    border-color: color-mix(in srgb, var(--quick-accent, var(--el-color-primary)) 36%, var(--el-border-color-lighter));
    box-shadow: var(--ms-skin-card-shadow-hover, 0 10px 26px rgba(16, 40, 80, 0.12));
    outline: none;
  }

  &__icon {
    flex: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    border-radius: var(--ms-radius-md);
    background: color-mix(in srgb, var(--quick-accent, var(--el-color-primary)) 13%, var(--el-bg-color));
    color: var(--quick-accent, var(--el-color-primary));
    font-size: 22px;
  }

  &__text {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
    flex: 1;

    strong {
      font-size: 15px;
      font-weight: 600;
      line-height: 1.35;
    }

    small {
      font-size: 12px;
      line-height: 1.55;
      color: var(--el-text-color-secondary);
    }
  }

  &__arrow {
    flex: none;
    color: var(--el-text-color-placeholder);
    transition: transform 0.22s ease, color 0.22s ease;
  }

  &:hover &__arrow {
    color: var(--quick-accent, var(--el-color-primary));
    transform: translateX(3px);
  }
}

.quick-empty {
  padding: 26px 20px;
  border: 1px dashed var(--el-border-color);
  border-radius: var(--ms-radius-md);
  background: color-mix(in srgb, var(--el-bg-color) 80%, transparent);
  color: var(--el-text-color-secondary);
  font-size: 13px;
  text-align: center;
}

/* ------------------------------ 模板特性 ------------------------------ */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 14px;
}

.feature-card {
  position: relative;
  min-width: 0;
  padding: 24px 22px 22px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-md);
  background: var(--el-bg-color);
  box-shadow: var(--home-card-shadow);
  overflow: hidden;
  transition: transform 0.22s ease, box-shadow 0.22s ease;

  &::after {
    content: '';
    position: absolute;
    right: -32px;
    top: -32px;
    width: 104px;
    height: 104px;
    border-radius: var(--ms-radius-circle);
    background: radial-gradient(circle, color-mix(in srgb, var(--el-color-primary) 11%, transparent), transparent 70%);
    pointer-events: none;
  }

  &:hover {
    transform: translateY(-2px);
    box-shadow: var(--ms-skin-card-shadow-hover, 0 10px 26px rgba(16, 40, 80, 0.12));
  }

  &__icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    margin-bottom: 14px;
    border-radius: var(--ms-radius-md);
    background: color-mix(in srgb, var(--el-color-primary) 11%, var(--el-bg-color));
    color: var(--el-color-primary);
    font-size: 21px;
  }

  h3 {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    line-height: 1.4;
    color: var(--el-text-color-primary);
  }

  p {
    margin: 8px 0 0;
    min-height: 66px;
    font-size: 13px;
    line-height: 1.8;
    color: var(--el-text-color-regular);
  }

  &__tags {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 16px;
  }
}

@media (max-width: 900px) {
  .hero-card__art {
    flex-basis: 30%;
    min-width: 190px;
  }

  .hero-card__logo {
    width: 96px;
    height: 96px;
    right: 24px;
    border-radius: 24px;
  }
}

@media (max-width: 680px) {
  .ms-home {
    padding: 14px;
    gap: 20px;
  }

  .hero-card__content {
    padding: 26px 22px 106px;
  }

  .hero-card__art {
    position: absolute;
    inset: auto 0 0 auto;
    width: 170px;
    height: 108px;
    min-width: 0;
    pointer-events: none;
  }

  .hero-card__logo {
    width: 64px;
    height: 64px;
    right: 22px;
    top: 36px;
    border-radius: 17px;
    box-shadow: 0 12px 24px rgba(132, 75, 47, 0.18);
  }

  .hero-waves {
    height: 100%;
  }

  .feature-card p {
    min-height: 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .hero-card__logo {
    animation: none;
  }

  .quick-card,
  .feature-card {
    transition: none;
  }
}
</style>
