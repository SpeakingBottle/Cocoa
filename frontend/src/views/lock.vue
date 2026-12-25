<template>
  <div class="lock-container">
    <!-- 粒子底：颜色不写死，脚本从 --el-color-primary 读取，跟着皮肤与明暗走 -->
    <canvas ref="particleCanvas" class="particle-bg" aria-hidden="true"></canvas>

    <div class="lock-main">
      <!-- 时钟：锁屏期间唯一持续变化的内容，用等宽数字防止秒数跳动 -->
      <div class="lock-clock">
        <div class="lock-time">{{ currentTime }}</div>
        <div class="lock-date">{{ currentDate }}</div>
      </div>

      <div class="lock-card">
        <div class="lock-identity">
          <div class="avatar-wrap">
            <img :src="userStore.avatar" class="lock-avatar" alt="" @error="onAvatarError" />
            <!-- 锁标记：与系统加载器同一线宽与圆角，不用 emoji -->
            <span class="lock-badge" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none">
                <rect x="4.6" y="10.2" width="14.8" height="10.2" rx="2.4" stroke="currentColor"
                  stroke-width="1.6" />
                <path d="M8.4 10.2V7.6a3.6 3.6 0 0 1 7.2 0v2.6" stroke="currentColor" stroke-width="1.6"
                  stroke-linecap="round" />
                <circle cx="12" cy="15.1" r="1.05" fill="currentColor" />
                <path d="M12 16.2v1.4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
              </svg>
            </span>
          </div>
          <div class="lock-username">{{ userStore.nickName }}</div>
          <div class="lock-hint">系统已锁定，请输入密码解锁</div>
        </div>

        <div class="lock-form" :class="{ shake: isShaking }">
          <el-input
            ref="passwordInput"
            v-model="password"
            :type="passwordVisible ? 'text' : 'password'"
            size="large"
            placeholder="请输入登录密码"
            autocomplete="off"
            aria-label="登录密码"
            @keyup.enter="handleUnlock"
            @input="clearError"
          >
            <template #prefix>
              <el-icon class="lock-input-icon"><Lock /></el-icon>
            </template>
            <template #suffix>
              <!-- 图标本身不可聚焦：补 role / tabindex / 状态，键盘与读屏才用得上（与登录页同一写法） -->
              <el-icon
                class="password-toggle"
                role="button"
                tabindex="0"
                :aria-label="passwordVisible ? '隐藏密码' : '显示密码'"
                :aria-pressed="passwordVisible"
                @click="passwordVisible = !passwordVisible"
                @keydown.enter.prevent="passwordVisible = !passwordVisible"
                @keydown.space.prevent="passwordVisible = !passwordVisible"
              >
                <Hide v-if="passwordVisible" />
                <View v-else />
              </el-icon>
            </template>
          </el-input>

          <el-button class="unlock-btn" type="primary" size="large" :loading="loading" @click="handleUnlock">
            {{ loading ? '解锁中…' : '解 锁' }}
          </el-button>

          <div class="lock-error" role="alert" aria-live="polite">{{ errorMsg }}</div>
        </div>

        <div class="lock-footer">
          <el-link type="info" :underline="false" @click="goLogin">退出重新登录</el-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { Lock, View, Hide } from '@element-plus/icons-vue'
import useUserStore from '@/store/modules/user'
import useLockStore from '@/store/modules/lock'
import { unlockScreen } from '@/api/login'
import defAva from '@/assets/images/profile.jpg'

/**
 * 锁屏页：全屏粒子底 + 时钟 + 解锁卡。
 *
 * 语言与主界面一致：颜色全部来自 `--el-*` 与皮肤主色，明暗跟 `html.dark`，不写死任何一套皮肤色。
 * 粒子画在 canvas 上，canvas 不认 CSS 变量，所以颜色从 `--el-color-primary` 读出来转成 rgb；
 * 换肤 / 切明暗时 `<html>` 的 class / style 会变，用 MutationObserver 重取一次。
 *
 * ⚠️ 粒子是持续动效：`prefers-reduced-motion` 下只画一帧静态粒子，不再跑 rAF。
 * ⚠️ 画布按 devicePixelRatio 放大，坐标仍按 CSS 像素计算，高分屏上连线不发虚。
 */

interface LockParticle {
  x: number
  y: number
  r: number
  dx: number
  dy: number
  /** 0~1 的随机种子：透明度由它与当前明暗档共同决定，切换明暗时不用重建粒子 */
  seed: number
}

const router = useRouter()
const userStore = useUserStore()
const lockStore = useLockStore()

const password = ref<string>('')
const passwordVisible = ref<boolean>(false)
const loading = ref<boolean>(false)
const errorMsg = ref<string>('')
const isShaking = ref<boolean>(false)
const currentTime = ref<string>('')
const currentDate = ref<string>('')
const passwordInput = ref<{ focus: () => void } | null>(null)
const particleCanvas = ref<HTMLCanvasElement | null>(null)

let clockTimer: ReturnType<typeof setInterval> | null = null
/** 抖错的复位计时：连续输错要能重新起抖，卸载时也要清（不然会往已卸载组件写 ref） */
let shakeTimer: ReturnType<typeof setTimeout> | null = null

let canvasCtx: CanvasRenderingContext2D | null = null
let particles: LockParticle[] = []
let viewW = 0
let viewH = 0
let frameId = 0
let animating = false
let resizeHandler: (() => void) | null = null
let themeObserver: MutationObserver | null = null
let motionQuery: MediaQueryList | null = null

/** 粒子颜色与明暗档；颜色是 `--el-color-primary` 的 rgb 分量拼接，alpha 由各粒子自己带 */
const palette = { rgb: '64, 158, 255', dark: false }

const onAvatarError = (e: Event) => {
  (e.target as HTMLImageElement).src = defAva
}

const startClock = () => {
  const update = () => {
    const now = new Date()
    const pad = (n: number) => String(n).padStart(2, '0')
    currentTime.value = `${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`
    const days = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
    currentDate.value = `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 ${days[now.getDay()]}`
  }
  update()
  clockTimer = setInterval(update, 1000)
}

const clearError = () => {
  errorMsg.value = ''
}

const handleUnlock = async () => {
  if (!password.value) {
    showError('请输入密码')
    return
  }
  if (loading.value) return
  loading.value = true
  errorMsg.value = ''
  try {
    await unlockScreen(password.value)
    const lockPath = lockStore.lockPath
    lockStore.unlockScreen()
    router.replace(lockPath)
  } catch (err: any) {
    const msg = err.message || err.toString()
    showError(msg)
    password.value = ''
    nextTick(() => passwordInput.value?.focus())
  } finally {
    loading.value = false
  }
}

const showError = (msg: string) => {
  errorMsg.value = msg
  isShaking.value = true
  if (shakeTimer) clearTimeout(shakeTimer)
  shakeTimer = setTimeout(() => {
    isShaking.value = false
    shakeTimer = null
  }, 600)
}

const goLogin = () => {
  lockStore.unlockScreen()
  userStore.logOut().then(() => {
    router.push('/login')
  })
}

const prefersReducedMotion = () =>
  typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches

/** 从 `<html>` 上取当前主色：handleThemeStyle 会把它写成内联样式，暗色档已按口径提亮 / 柔化 */
const readPrimaryRgb = (): string => {
  const raw = getComputedStyle(document.documentElement).getPropertyValue('--el-color-primary').trim()
  const hex = raw.match(/^#([0-9a-fA-F]{6})$/)
  if (hex) {
    return [0, 2, 4].map((i) => parseInt(hex[1].slice(i, i + 2), 16)).join(', ')
  }
  const rgb = raw.match(/^rgba?\(([^)]+)\)$/)
  if (rgb) {
    return rgb[1]
      .split(',')
      .slice(0, 3)
      .map((v) => v.trim())
      .join(', ')
  }
  // 应用还没写主色时的回落：Element Plus 默认蓝
  return '64, 158, 255'
}

const refreshPalette = () => {
  palette.rgb = readPrimaryRgb()
  palette.dark = document.documentElement.classList.contains('dark')
  // 静态粒子没有下一帧，换肤 / 切明暗后要立即重画
  if (prefersReducedMotion()) paint()
}

const buildParticles = () => {
  // 窄屏少画一些：锁屏可能长时间停留，移动端省电优先
  const count = viewW <= 640 ? 36 : 80
  particles = Array.from({ length: count }, () => ({
    x: Math.random() * viewW,
    y: Math.random() * viewH,
    r: Math.random() * 1.6 + 0.8,
    dx: (Math.random() - 0.5) * 0.5,
    dy: (Math.random() - 0.5) * 0.5,
    seed: Math.random()
  }))
}

const paint = () => {
  const ctx = canvasCtx
  if (!ctx) return
  ctx.clearRect(0, 0, viewW, viewH)

  // 浅色档压得更淡、深色档提得更亮：同一个主色在两种底色上读起来才一致
  const dotBase = palette.dark ? 0.22 : 0.12
  const dotRange = palette.dark ? 0.34 : 0.26
  for (const p of particles) {
    ctx.beginPath()
    ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
    ctx.fillStyle = `rgba(${palette.rgb},${dotBase + p.seed * dotRange})`
    ctx.fill()
    p.x += p.dx
    p.y += p.dy
    if (p.x < 0 || p.x > viewW) p.dx *= -1
    if (p.y < 0 || p.y > viewH) p.dy *= -1
  }

  const lineBase = palette.dark ? 0.26 : 0.15
  for (let i = 0; i < particles.length; i++) {
    const a = particles[i]
    for (let j = i + 1; j < particles.length; j++) {
      const b = particles[j]
      const dist = Math.hypot(a.x - b.x, a.y - b.y)
      if (dist < 120) {
        ctx.beginPath()
        ctx.moveTo(a.x, a.y)
        ctx.lineTo(b.x, b.y)
        ctx.strokeStyle = `rgba(${palette.rgb},${lineBase * (1 - dist / 120)})`
        ctx.lineWidth = 0.6
        ctx.stroke()
      }
    }
  }
}

const loop = () => {
  if (!animating) return
  paint()
  frameId = requestAnimationFrame(loop)
}

const startMotion = () => {
  if (prefersReducedMotion()) {
    paint()
    return
  }
  if (animating) return
  animating = true
  loop()
}

const stopMotion = () => {
  animating = false
  cancelAnimationFrame(frameId)
}

const onMotionPreferenceChange = () => {
  if (prefersReducedMotion()) {
    stopMotion()
    paint()
  } else {
    startMotion()
  }
}

const initParticles = () => {
  const canvas = particleCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  canvasCtx = ctx

  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    viewW = window.innerWidth
    viewH = window.innerHeight
    canvas.width = Math.floor(viewW * dpr)
    canvas.height = Math.floor(viewH * dpr)
    canvas.style.width = `${viewW}px`
    canvas.style.height = `${viewH}px`
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    buildParticles()
    paint()
  }

  resizeHandler = resize
  window.addEventListener('resize', resize)
  refreshPalette()
  resize()
  startMotion()

  // 换肤与明暗切换都写 `<html>` 的 class / style；data-skin 变化也一并盯着，防止以后换肤改成只改属性
  themeObserver = new MutationObserver(refreshPalette)
  themeObserver.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['class', 'style', 'data-skin']
  })

  motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
  motionQuery.addEventListener('change', onMotionPreferenceChange)
}

onMounted(() => {
  startClock()
  initParticles()
  nextTick(() => passwordInput.value?.focus())
})

onBeforeUnmount(() => {
  if (clockTimer) clearInterval(clockTimer)
  if (shakeTimer) clearTimeout(shakeTimer)
  stopMotion()
  themeObserver?.disconnect()
  motionQuery?.removeEventListener('change', onMotionPreferenceChange)
  if (resizeHandler) window.removeEventListener('resize', resizeHandler)
})
</script>

<style scoped>
/*
 * 全屏底：中性页底色 + 一层主色光晕 + 斜向渐变，颜色全部由 `--el-*` 与主色派生。
 * 先写一组纯令牌兜底，再写 color-mix 版本；不支持 color-mix 的浏览器退回纯底色。
 */
.lock-container {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 32px 16px;
  overflow-y: auto;
  background-color: var(--el-bg-color-page);
  background-image: linear-gradient(158deg, var(--el-bg-color-page) 0%, var(--el-bg-color) 100%);
  background-image:
    radial-gradient(44% 40% at 82% 8%, color-mix(in srgb, var(--el-color-primary) 8%, transparent), transparent 72%),
    radial-gradient(74% 62% at 50% 38%, color-mix(in srgb, var(--el-color-primary) 10%, transparent), transparent 74%),
    linear-gradient(158deg, var(--el-bg-color-page) 0%, color-mix(in srgb, var(--el-bg-color-page) 90%, var(--el-color-primary)) 58%, var(--el-bg-color-page) 100%);
  color: var(--el-text-color-primary);
}

.particle-bg {
  /* fixed：窄屏内容超长、容器滚动时粒子仍铺满视口，不跟着滚走 */
  position: fixed;
  inset: 0;
  z-index: 0;
}

/* margin-block: auto 让内容在视口里居中；内容高于视口时从顶部开始滚动，不会被裁掉 */
.lock-main {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  /* 宽度定在整块内容上：卡片是 100%，父级不撑开的话窄屏会缩成内容最小宽 */
  width: 100%;
  max-width: 360px;
  margin-block: auto;
}

.lock-clock {
  text-align: center;
  margin-bottom: 32px;
}

.lock-time {
  font-size: 64px;
  font-weight: 200;
  line-height: 1.1;
  letter-spacing: 2px;
  color: var(--el-text-color-primary);
  font-variant-numeric: tabular-nums;
}

.lock-date {
  margin-top: 8px;
  font-size: 14px;
  letter-spacing: 1px;
  color: var(--el-text-color-secondary);
}

/* 解锁卡：与登录卡同一套圆角与柔阴影；88% 不透明 + 背景模糊，粒子从卡下透出一点色晕 */
.lock-card {
  width: 360px;
  max-width: 100%;
  display: flex;
  flex-direction: column;
  padding: 32px 36px 24px;
  border-radius: var(--ms-radius-lg);
  border: 1px solid var(--el-border-color-lighter);
  background: var(--el-bg-color-overlay);
  background: color-mix(in srgb, var(--el-bg-color-overlay) 88%, transparent);
  backdrop-filter: blur(18px) saturate(120%);
  -webkit-backdrop-filter: blur(18px) saturate(120%);
  box-shadow: 0 1px 2px rgba(16, 40, 80, 0.05), 0 18px 44px rgba(16, 40, 80, 0.14);
}

html.dark .lock-card {
  border-color: rgba(255, 255, 255, 0.1);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3), 0 20px 48px rgba(0, 0, 0, 0.45);
}

.lock-identity {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.avatar-wrap {
  position: relative;
  margin-bottom: 12px;
}

.lock-avatar {
  display: block;
  width: 72px;
  height: 72px;
  border-radius: var(--ms-radius-circle);
  object-fit: cover;
  border: 1px solid color-mix(in srgb, var(--el-color-primary) 30%, transparent);
}

.lock-badge {
  position: absolute;
  right: -4px;
  bottom: -4px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  border-radius: var(--ms-radius-circle);
  border: 1px solid var(--el-border-color-lighter);
  background: var(--el-bg-color-overlay);
  color: var(--el-color-primary);
}

.lock-badge svg {
  display: block;
  width: 15px;
  height: 15px;
}

.lock-username {
  font-size: 16px;
  font-weight: 600;
  line-height: 24px;
  color: var(--el-text-color-primary);
}

.lock-hint {
  margin-top: 2px;
  margin-bottom: 22px;
  font-size: 13px;
  line-height: 20px;
  color: var(--el-text-color-secondary);
}

.lock-form {
  display: flex;
  flex-direction: column;
}

.lock-input-icon {
  color: var(--el-text-color-placeholder);
}

.password-toggle {
  cursor: pointer;
  color: var(--el-text-color-secondary);
  transition: color var(--ms-duration-fast) var(--ms-ease);
}

.password-toggle:hover,
.password-toggle:focus-visible {
  color: var(--el-color-primary);
}

/* 键盘走到这枚图标时要有可见焦点框：它是个 14px 的图标，默认 outline 也够用 */
.password-toggle:focus-visible {
  outline: 2px solid var(--el-color-primary);
  outline-offset: 2px;
  border-radius: var(--ms-radius-xs);
}

.unlock-btn {
  width: 100%;
  margin-top: 12px;
}

/* 常驻一行高度：出错时只换文字，卡片不往上跳。
   ⚠️ 不叫 .error-msg：若依全局（ruoyi.scss）有同名类，会带出红底、左条与内边距 */
.lock-error {
  min-height: 18px;
  margin-top: 10px;
  font-size: 13px;
  line-height: 18px;
  text-align: center;
  color: var(--el-color-danger);
}

.lock-footer {
  margin-top: 18px;
  text-align: center;
}

.lock-form.shake {
  animation: lock-shake 0.5s ease;
}

@keyframes lock-shake {
  0%,
  100% {
    transform: translateX(0);
  }

  20% {
    transform: translateX(-8px);
  }

  40% {
    transform: translateX(8px);
  }

  60% {
    transform: translateX(-6px);
  }

  80% {
    transform: translateX(6px);
  }
}

@media (max-width: 640px) {
  .lock-container {
    padding: 24px 16px;
  }

  .lock-clock {
    margin-bottom: 24px;
  }

  .lock-time {
    font-size: 44px;
    letter-spacing: 1px;
  }

  .lock-date {
    font-size: 13px;
  }

  .lock-card {
    width: 100%;
    padding: 26px 22px 20px;
  }

  .lock-avatar {
    width: 64px;
    height: 64px;
  }

  .lock-hint {
    margin-bottom: 18px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .lock-form.shake {
    animation: none;
  }

  .password-toggle {
    transition: none;
  }
}

/* 慕斯锁屏背景：原味皮肤使用原创分层奶油波浪，风味皮肤跟随当前亮/暗艺术图；
   粒子画布叠在上层，解锁卡保持毛玻璃。此处放在原令牌兜底之后以覆盖纯渐变。 */
.lock-container {
  background-image: radial-gradient(56% 52% at 18% 12%, rgba(255, 255, 255, 0.32), transparent 72%),
    url("../assets/images/login-mousse.svg");
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
}

html.dark .lock-container {
  background-image: linear-gradient(rgba(22, 14, 12, 0.7), rgba(22, 14, 12, 0.8)),
    url("../assets/images/login-mousse.svg");
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
}

html[data-skin]:not([data-skin='default']) .lock-container {
  background-image: var(--ms-skin-page-art);
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
}

html.dark[data-skin]:not([data-skin='default']) .lock-container {
  background-image: linear-gradient(rgba(10, 10, 12, 0.32), rgba(10, 10, 12, 0.44)), var(--ms-skin-page-art);
}

@media (max-width: 640px) {
  html[data-skin]:not([data-skin='default']) .lock-container {
    background-image: var(--ms-skin-mobile-art);
  }
}

@media (prefers-reduced-motion: reduce) {
  .particle-bg {
    opacity: 0.55;
  }
}
</style>
