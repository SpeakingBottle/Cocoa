<template>
  <div class="login-page">
    <main class="login-shell">
      <!-- 品牌区：标识、名称、定位，全部随皮肤取当前标识 -->
      <section class="login-brand" aria-label="慕斯">
        <div class="login-brand__mark">
          <img :src="brandMark" :alt="`${title}标识`" />
        </div>
        <p class="login-brand__eyebrow">MOUSSE ADMIN</p>
        <h1 class="login-brand__title">{{ title }}</h1>
        <p class="login-brand__tagline">分层清晰的后台管理模板</p>
        <p class="login-brand__desc">轻盈的界面之下，是秩序分明的权限、流程与组件。</p>
        <ul class="login-brand__notes" aria-label="模板特性">
          <li><i aria-hidden="true" />多皮肤与明暗外观</li>
          <li><i aria-hidden="true" />若依原生后台能力</li>
          <li><i aria-hidden="true" />示例工单流程与数据范围</li>
        </ul>
      </section>

      <!-- 账号登录卡：仅账号、密码、验证码、记住密码、登录与可选注册入口 -->
      <section class="login-card" aria-labelledby="login-card-title">
        <header class="login-card__head">
          <h2 id="login-card-title">欢迎回来</h2>
          <p>使用账号密码登录{{ title }}</p>
        </header>

        <el-form ref="loginRef" :model="loginForm" :rules="loginRules" class="login-form" @submit.prevent>
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              type="text"
              size="large"
              autocomplete="username"
              placeholder="请输入账号"
              aria-label="账号"
            >
              <template #prefix>
                <svg-icon icon-class="user" class="input-icon" />
              </template>
            </el-input>
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              :type="passwordVisible ? 'text' : 'password'"
              size="large"
              autocomplete="current-password"
              placeholder="请输入密码"
              aria-label="密码"
              @keyup.enter="handleLogin"
            >
              <template #prefix>
                <svg-icon icon-class="password" class="input-icon" />
              </template>
              <template #suffix>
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
          </el-form-item>

          <el-form-item v-if="captchaEnabled" prop="code">
            <div class="captcha-row">
              <el-input
                v-model="loginForm.code"
                size="large"
                autocomplete="off"
                placeholder="请输入验证码"
                aria-label="验证码"
                @keyup.enter="handleLogin"
              >
                <template #prefix>
                  <svg-icon icon-class="validCode" class="input-icon" />
                </template>
              </el-input>
              <button type="button" class="captcha-box" title="点击刷新验证码" aria-label="刷新验证码" @click="getCode">
                <img :src="codeUrl" alt="验证码" class="captcha-img" />
              </button>
            </div>
          </el-form-item>

          <div class="login-options">
            <el-checkbox v-model="loginForm.rememberMe">记住密码</el-checkbox>
            <router-link v-if="register" class="login-register" to="/register">注册账号</router-link>
          </div>

          <el-button
            class="login-submit"
            type="primary"
            size="large"
            :disabled="loading"
            :aria-busy="loading"
            @click.prevent="handleLogin"
          >
            <span v-if="loading" class="login-submit__loading" aria-hidden="true" v-html="MOUSSE_LOADING_SVG" />
            <span>{{ loading ? '登录中…' : '登 录' }}</span>
          </el-button>
        </el-form>
      </section>
    </main>

    <footer class="login-footer">{{ footerContent }}</footer>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { FormInstance, FormRules } from 'element-plus'
import Cookies from 'js-cookie'
import { Hide, View } from '@element-plus/icons-vue'
import { getCodeImg } from '@/api/login'
import { getConfigKey } from '@/api/system/config'
import { decrypt, encrypt } from '@/utils/jsencrypt'
import { isSafeInternalPath } from '@/utils/validate'
import useUserStore from '@/store/modules/user'
import useSettingsStore from '@/store/modules/settings'
import { getSkin } from '@/config/skins'
import { MOUSSE_LOADING_SVG } from '@/config/loading'
import defaultSettings from '@/settings'

const title = import.meta.env.VITE_APP_TITLE
const footerContent = defaultSettings.footerContent
const userStore = useUserStore()
const settingsStore = useSettingsStore()
const route = useRoute()
const router = useRouter()

/** 登录卡与品牌区标识：与侧栏使用同一份皮肤映射。 */
const brandMark = computed(() => getSkin(settingsStore.skin).mark)

const loginRef = ref<FormInstance>()
const loginForm = ref({
  username: '',
  password: '',
  rememberMe: false,
  code: '',
  uuid: ''
})
const loginRules: FormRules = {
  username: [{ required: true, trigger: 'blur', message: '请输入您的账号' }],
  password: [{ required: true, trigger: 'blur', message: '请输入您的密码' }],
  code: [{ required: true, trigger: 'change', message: '请输入验证码' }]
}

const codeUrl = ref('')
const loading = ref(false)
const passwordVisible = ref(false)
const captchaEnabled = ref(true)
const register = ref(false)

watch(
  () => route.query.redirect,
  (value) => {
    // 守卫已按 encodeURIComponent 写入；router 解析 query 时会解码一次。
    void value
  }
)

async function handleLogin(): Promise<void> {
  if (loading.value) return
  const valid = await loginRef.value?.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  if (loginForm.value.rememberMe) {
    Cookies.set('username', loginForm.value.username, { expires: 30 })
    Cookies.set('password', encrypt(loginForm.value.password) || '', { expires: 30 })
    Cookies.set('rememberMe', String(loginForm.value.rememberMe) as any, { expires: 30 })
  } else {
    Cookies.remove('username')
    Cookies.remove('password')
    Cookies.remove('rememberMe')
  }
  try {
    await userStore.login({
      username: loginForm.value.username,
      password: loginForm.value.password,
      code: loginForm.value.code,
      uuid: loginForm.value.uuid
    })
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : ''
    if (isSafeInternalPath(redirect)) {
      router.push(redirect)
    } else {
      router.push({ path: '/', query: otherQueryParams() })
    }
  } catch {
    loading.value = false
    if (captchaEnabled.value) getCode()
  }
}

/** 不在回跳地址里的查询参数继续带到首页。 */
function otherQueryParams(): Record<string, any> {
  const query = route.query
  return Object.keys(query).reduce<Record<string, any>>((acc, key) => {
    if (key !== 'redirect') acc[key] = query[key]
    return acc
  }, {})
}

function getCode(): void {
  getCodeImg()
    .then((res) => {
      captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled
      if (captchaEnabled.value) {
        codeUrl.value = 'data:image/gif;base64,' + res.img
        loginForm.value.uuid = res.uuid
      }
    })
    .catch(() => {})
}

function restoreRemembered(): void {
  const username = Cookies.get('username')
  const password = Cookies.get('password')
  const rememberMe = Cookies.get('rememberMe')
  loginForm.value.username = username === undefined ? loginForm.value.username : username
  loginForm.value.password = password === undefined ? loginForm.value.password : decrypt(password) || ''
  loginForm.value.rememberMe = rememberMe === undefined ? false : rememberMe === 'true'
}

restoreRemembered()

onMounted(async () => {
  getCode()
  try {
    const res = await getConfigKey('sys.account.registerUser')
    // 后端 AjaxResult.success(String) 把参数值放在 msg（原生契约）；兼容后续以 data 承载结构化值。
    const registerFlag = res.data !== undefined && res.data !== null ? res.data : res.msg
    register.value = String(registerFlag) === 'true'
  } catch {
    register.value = false
  }
})
</script>

<style lang="scss" scoped>
.login-page {
  position: relative;
  isolation: isolate;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  height: 100%;
  overflow: auto;
  box-sizing: border-box;
  background-color: #fff6ec;
  background-image: url('../assets/images/login-mousse.svg');
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
  color: #3b2a26;
}

.login-page::before {
  content: '';
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background: radial-gradient(48% 54% at 14% 10%, rgba(255, 255, 255, 0.3), transparent 74%);
}

/* 风味皮肤与暗色背景依赖全局 html 状态，统一放在文件末尾的非 scoped 样式块。 */

.login-shell {
  position: relative;
  z-index: 1;
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: clamp(40px, 8vw, 132px);
  width: min(1180px, 100%);
  margin: 0 auto;
  padding: 44px 28px 28px;
  box-sizing: border-box;
}

/* ------------------------------ 品牌区 ------------------------------ */
.login-brand {
  flex: 0 1 480px;
  min-width: 0;
  color: #3b2a26;
}

.login-brand__mark {
  width: 76px;
  height: 76px;
  margin-bottom: 22px;
  border-radius: 20px;
  box-shadow: 0 12px 30px rgba(132, 75, 47, 0.22), 0 2px 6px rgba(132, 75, 47, 0.12);
  overflow: hidden;

  img {
    display: block;
    width: 100%;
    height: 100%;
  }
}

.login-brand__eyebrow {
  margin: 0 0 10px;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.32em;
  color: #a65f32;
}

.login-brand__title {
  margin: 0;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', 'SimSun', serif;
  font-size: clamp(48px, 6vw, 76px);
  font-weight: 700;
  line-height: 1.12;
  letter-spacing: 0.1em;
  color: #3b2a26;
  text-shadow: 0 2px 18px rgba(255, 255, 255, 0.55);
}

.login-brand__tagline {
  margin: 18px 0 0;
  font-size: clamp(18px, 2vw, 22px);
  font-weight: 500;
  letter-spacing: 0.08em;
  color: #6b3f2b;
}

.login-brand__desc {
  max-width: 390px;
  margin: 12px 0 0;
  font-size: 14px;
  line-height: 1.85;
  color: rgba(59, 42, 38, 0.72);
}

.login-brand__notes {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 22px;
  margin: 28px 0 0;
  padding: 0;
  list-style: none;

  li {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: rgba(59, 42, 38, 0.76);
  }

  i {
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: var(--ms-radius-circle);
    background: #b4587a;
    box-shadow: 0 0 0 3px rgba(180, 88, 122, 0.13);
  }
}

/* ------------------------------ 登录卡 ------------------------------ */
.login-card {
  flex: 0 0 404px;
  width: 404px;
  max-width: 100%;
  box-sizing: border-box;
  padding: 36px 34px 30px;
  border-radius: var(--ms-radius-lg);
  border: 1px solid rgba(255, 255, 255, 0.72);
  background: rgba(255, 252, 248, 0.76);
  backdrop-filter: blur(26px) saturate(135%);
  -webkit-backdrop-filter: blur(26px) saturate(135%);
  box-shadow: 0 2px 6px rgba(126, 69, 43, 0.06), 0 24px 60px rgba(126, 69, 43, 0.17);
}

.login-card__head {
  margin-bottom: 24px;

  h2 {
    margin: 0;
    font-size: 22px;
    font-weight: 600;
    line-height: 1.35;
    color: #3b2a26;
  }

  p {
    margin: 6px 0 0;
    font-size: 13px;
    color: #8c6f62;
  }
}

.login-form {
  :deep(.el-form-item) {
    margin-bottom: 20px;
  }

  :deep(.el-input__wrapper) {
    min-height: 44px;
    padding: 1px 14px;
    border-radius: var(--ms-radius-md);
    background: rgba(255, 255, 255, 0.7);
    box-shadow: 0 0 0 1px rgba(138, 98, 77, 0.2) inset;
    transition: box-shadow 0.2s, background 0.2s;
  }

  :deep(.el-input__wrapper:hover) {
    box-shadow: 0 0 0 1px rgba(166, 95, 50, 0.46) inset;
  }

  :deep(.el-input__wrapper.is-focus) {
    background: rgba(255, 255, 255, 0.94);
    box-shadow: 0 0 0 1px var(--el-color-primary) inset, 0 0 0 3px color-mix(in srgb, var(--el-color-primary) 14%, transparent);
  }

  :deep(.el-input__inner) {
    height: 42px;
    color: #3b2a26;
  }

  :deep(.el-input__inner::placeholder) {
    color: #a58e83;
  }
}

.input-icon {
  width: 16px;
  height: 16px;
  color: #b08b77;
}

.password-toggle {
  cursor: pointer;
  color: #a58e83;
  font-size: 16px;
  outline: none;

  &:hover,
  &:focus-visible {
    color: var(--el-color-primary);
  }
}

.captcha-row {
  display: flex;
  align-items: stretch;
  gap: 10px;
  width: 100%;

  :deep(.el-input) {
    flex: 1;
    min-width: 0;
  }
}

.captcha-box {
  flex: 0 0 112px;
  width: 112px;
  height: 44px;
  padding: 0;
  overflow: hidden;
  border: 1px solid rgba(138, 98, 77, 0.2);
  border-radius: var(--ms-radius-md);
  background: rgba(255, 255, 255, 0.8);
  cursor: pointer;

  &:hover {
    border-color: var(--el-color-primary);
  }

  &:focus-visible {
    outline: 2px solid var(--el-color-primary);
    outline-offset: 2px;
  }
}

.captcha-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.login-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 24px;
  margin: -2px 0 18px;
  font-size: 13px;

  :deep(.el-checkbox__label) {
    color: #72594d;
    font-size: 13px;
  }
}

.login-register {
  color: var(--el-color-primary);
  font-weight: 500;
  text-decoration: none;

  &:hover {
    text-decoration: underline;
  }
}

.login-submit {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  height: 46px;
  border-radius: var(--ms-radius-md);
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.08em;
  box-shadow: 0 8px 20px color-mix(in srgb, var(--el-color-primary) 24%, transparent);
}

.login-submit__loading {
  display: inline-flex;
  width: 18px;
  height: 18px;

  :deep(svg) {
    width: 100%;
    height: 100%;
    animation: login-swirl 2.2s linear infinite;
  }

  :deep(circle) {
    fill: none;
    stroke: currentColor;
    stroke-width: 4;
    stroke-linecap: round;
  }

  :deep(.ms-swirl-arc--outer) {
    stroke-dasharray: 82 32;
  }

  :deep(.ms-swirl-arc--middle) {
    stroke-dasharray: 50 23;
  }

  :deep(.ms-swirl-arc--inner) {
    stroke-dasharray: 22 13;
  }

  :deep(.ms-swirl-dot) {
    fill: currentColor;
    stroke: none;
  }
}

@keyframes login-swirl {
  to {
    transform: rotate(360deg);
  }
}

.login-footer {
  position: relative;
  z-index: 1;
  padding: 10px 16px 20px;
  text-align: center;
  font-size: 12px;
  letter-spacing: 0.04em;
  color: rgba(59, 42, 38, 0.62);
}

/* 暗色覆盖属于全局 html 状态，统一放在文件末尾的非 scoped 样式块，避免 :global 后代选择器被错误编译。 */
@media (max-width: 900px) {
  .login-shell {
    gap: 32px;
    padding-inline: 22px;
  }

  .login-brand {
    flex-basis: 360px;
  }

  .login-brand__notes {
    display: none;
  }
}

@media (max-width: 720px) {
  .login-shell {
    flex-direction: column;
    justify-content: center;
    gap: 24px;
    padding: 28px 18px 18px;
  }

  .login-brand {
    flex: none;
    width: 100%;
    max-width: 404px;
    text-align: center;
  }

  .login-brand__mark {
    width: 58px;
    height: 58px;
    margin: 0 auto 14px;
    border-radius: 16px;
  }

  .login-brand__title {
    font-size: 40px;
  }

  .login-brand__tagline {
    margin-top: 8px;
    font-size: 15px;
  }

  .login-brand__desc {
    display: none;
  }

  .login-card {
    flex: none;
    width: 100%;
    max-width: 404px;
    padding: 28px 24px 24px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .login-submit__loading :deep(svg) {
    animation: none;
    opacity: 0.8;
  }
}
</style>

<!--
  皮肤 / 明暗取决于根元素 html 上的状态，不属于组件局部作用域，因此单独使用非 scoped 样式块。
  所有选择器都以 .login-* 或登录表单内部类为前缀，只在登录页 DOM 上生效。不要在 scoped 块里给
  :global 只包住 html 状态再在后面追加后代类——当前 Vue SFC 编译链会把后代选择器丢掉，导致规则命中整个 html。
-->
<style lang="scss">
/* 风味皮肤：跟随同名皮肤的亮 / 暗艺术图与柔和的色彩叠层。 */
html[data-skin]:not([data-skin='default']) .login-page {
  background-image: var(--ms-skin-page-art);
}

html.dark .login-page {
  background-color: #1b1310;
  background-image: linear-gradient(rgba(24, 15, 12, 0.68), rgba(24, 15, 12, 0.78)),
    url('../assets/images/login-mousse.svg');
  color: #fff6ec;
}

html.dark[data-skin]:not([data-skin='default']) .login-page {
  background-image: linear-gradient(rgba(12, 10, 12, 0.42), rgba(12, 10, 12, 0.52)), var(--ms-skin-page-art);
}

/* 暗色：保持暖可可调的玻璃卡，文字交给明亮的奶油色。 */
html.dark .login-brand {
  color: #fff6ec;

  .login-brand__eyebrow {
    color: #f0c38e;
  }

  .login-brand__title {
    color: #fff6ec;
    text-shadow: 0 2px 24px rgba(0, 0, 0, 0.35);
  }

  .login-brand__tagline {
    color: #ffe1c4;
  }

  .login-brand__desc,
  .login-brand__notes li {
    color: rgba(255, 246, 236, 0.76);
  }

  .login-brand__mark {
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.38);
  }
}

html.dark .login-card {
  border-color: rgba(255, 255, 255, 0.1);
  background: rgba(27, 22, 21, 0.76);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.24), 0 28px 70px rgba(0, 0, 0, 0.44);
}

html.dark .login-card__head {
  h2 {
    color: #fff6ec;
  }

  p {
    color: rgba(255, 240, 226, 0.62);
  }
}

html.dark .login-form {
  .el-input__wrapper {
    background: rgba(255, 255, 255, 0.055);
    box-shadow: 0 0 0 1px rgba(255, 236, 216, 0.15) inset;
  }

  .el-input__wrapper:hover {
    box-shadow: 0 0 0 1px rgba(255, 220, 186, 0.36) inset;
  }

  .el-input__wrapper.is-focus {
    background: rgba(255, 255, 255, 0.085);
    box-shadow: 0 0 0 1px var(--el-color-primary) inset, 0 0 0 3px color-mix(in srgb, var(--el-color-primary) 22%, transparent);
  }

  .el-input__inner {
    color: #fff6ec;
  }

  .el-input__inner::placeholder {
    color: rgba(255, 236, 216, 0.44);
  }
}

html.dark .input-icon,
html.dark .password-toggle {
  color: rgba(255, 226, 198, 0.62);
}

html.dark .captcha-box {
  border-color: rgba(255, 236, 216, 0.16);
  background: rgba(255, 255, 255, 0.82);
}

html.dark .login-options .el-checkbox__label {
  color: rgba(255, 240, 226, 0.74);
}

html.dark .login-footer {
  color: rgba(255, 246, 236, 0.56);
}
</style>
