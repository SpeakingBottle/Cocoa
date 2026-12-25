<template>
  <div class="login">
    <!-- 单卡居中：系统标识、名称、账号密码与验证码；不写项目介绍或宣传文字 -->
    <el-form ref="loginRef" :model="loginForm" :rules="loginRules" class="login-form" @submit.prevent>
      <div class="login-mark"><img :src="brandMark" alt="" /></div>
      <h3 class="title">{{ title }}</h3>
      <el-form-item prop="username">
        <el-input
          v-model="loginForm.username"
          type="text"
          size="large"
          auto-complete="off"
          placeholder="请输入账号"
          aria-label="账号"
        >
          <template #prefix><svg-icon icon-class="user" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="password">
        <el-input
          v-model="loginForm.password"
          :type="passwordVisible ? 'text' : 'password'"
          size="large"
          auto-complete="off"
          placeholder="请输入密码"
          aria-label="密码"
          @keyup.enter="handleLogin"
        >
          <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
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
        <el-input
          v-model="loginForm.code"
          size="large"
          auto-complete="off"
          placeholder="请输入验证码"
          aria-label="验证码"
          style="width: 63%"
          @keyup.enter="handleLogin"
        >
          <template #prefix><svg-icon icon-class="validCode" class="el-input__icon input-icon" /></template>
        </el-input>
        <div class="login-code">
          <img :src="codeUrl" alt="验证码" title="点击刷新验证码" class="login-code-img" @click="getCode" />
        </div>
      </el-form-item>
      <div class="login-options">
        <el-checkbox v-model="loginForm.rememberMe">记住密码</el-checkbox>
        <router-link v-if="register" class="link-type" to="/register">注册账号</router-link>
      </div>
      <el-form-item style="width: 100%">
        <el-button :loading="loading" size="large" type="primary" style="width: 100%" @click.prevent="handleLogin">
          <span v-if="!loading">登 录</span>
          <span v-else>登 录 中...</span>
        </el-button>
      </el-form-item>
    </el-form>
    <div class="el-login-footer">
      <span>{{ footerContent }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter, type LocationQueryRaw } from 'vue-router'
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
import defaultSettings from '@/settings'

const title = import.meta.env.VITE_APP_TITLE
const footerContent = defaultSettings.footerContent
const userStore = useUserStore()
const settingsStore = useSettingsStore()
const route = useRoute()
const router = useRouter()

/** 登录卡顶部标识：与侧栏、favicon 使用同一份皮肤映射。 */
const brandMark = computed(() => getSkin(settingsStore.skin).mark)

const loginRef = ref<FormInstance>()
const loginForm = reactive({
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

async function handleLogin(): Promise<void> {
  if (loading.value) return
  const valid = await loginRef.value?.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  if (loginForm.rememberMe) {
    Cookies.set('username', loginForm.username, { expires: 30 })
    Cookies.set('password', encrypt(loginForm.password) || '', { expires: 30 })
    Cookies.set('rememberMe', String(loginForm.rememberMe), { expires: 30 })
  } else {
    Cookies.remove('username')
    Cookies.remove('password')
    Cookies.remove('rememberMe')
  }
  try {
    await userStore.login({
      username: loginForm.username,
      password: loginForm.password,
      code: loginForm.code,
      uuid: loginForm.uuid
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
function otherQueryParams(): LocationQueryRaw {
  const query = route.query
  return Object.keys(query).reduce<LocationQueryRaw>((acc, key) => {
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
        loginForm.uuid = res.uuid
      }
    })
    .catch(() => {})
}

function restoreRemembered(): void {
  const username = Cookies.get('username')
  const password = Cookies.get('password')
  const rememberMe = Cookies.get('rememberMe')
  loginForm.username = username === undefined ? loginForm.username : username
  loginForm.password = password === undefined ? loginForm.password : decrypt(password) || ''
  loginForm.rememberMe = rememberMe === undefined ? false : rememberMe === 'true'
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
.login {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  padding: 16px;
  box-sizing: border-box;
  background-color: #fff6ec;
  background-image: url('../assets/images/login-mousse.svg');
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
}

.title {
  margin: 0 auto 22px;
  text-align: center;
  font-size: 20px;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--el-text-color-regular);
}

/* 系统标识：与侧栏左上角、浏览器标签页同一枚，随皮肤换内芯 */
.login-mark {
  display: flex;
  justify-content: center;
  margin-bottom: 8px;
}

.login-mark img {
  display: block;
  width: 44px;
  height: 44px;
}

.login-form {
  width: 400px;
  max-width: 100%;
  padding: 25px 25px 5px;
  box-sizing: border-box;
  border-radius: var(--ms-radius-lg);
  background: var(--el-bg-color-overlay);
  box-shadow: var(--el-box-shadow-light);
  z-index: 1;

  .el-input {
    height: 40px;
    input {
      height: 40px;
    }
  }

  .input-icon {
    height: 39px;
    width: 14px;
    margin-left: 0;
  }
}

.password-toggle {
  cursor: pointer;
  color: var(--el-text-color-secondary);

  &:hover,
  &:focus-visible {
    color: var(--el-color-primary);
  }

  &:focus-visible {
    outline: 2px solid var(--el-color-primary);
    outline-offset: 2px;
    border-radius: var(--ms-radius-xs);
  }
}

.login-code {
  width: 33%;
  height: 40px;
  float: right;
  margin-left: auto;

  img {
    cursor: pointer;
    vertical-align: middle;
  }
}

.login-code-img {
  height: 40px;
  padding-left: 12px;
}

.login-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 0 0 22px;
}

.el-login-footer {
  height: 40px;
  line-height: 40px;
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  text-align: center;
  font-size: 12px;
  letter-spacing: 0.04em;
  color: rgba(59, 42, 38, 0.7);
  pointer-events: none;
  z-index: 1;
}
</style>

<!--
  皮肤 / 明暗取决于根元素 html 上的状态，不属于组件局部作用域，因此单独使用非 scoped 样式块。
  所有选择器都以 .login 前缀开头，只在登录页 DOM 上生效。
-->
<style lang="scss">
html[data-skin]:not([data-skin='default']) .login {
  background-image: var(--ms-skin-page-art);
}

html.dark .login {
  background-color: #1b1310;
  background-image: linear-gradient(rgba(24, 15, 12, 0.68), rgba(24, 15, 12, 0.78)),
    url('../assets/images/login-mousse.svg');
}

html.dark[data-skin]:not([data-skin='default']) .login {
  background-color: #10131a;
  background-image: linear-gradient(rgba(12, 10, 12, 0.42), rgba(12, 10, 12, 0.52)), var(--ms-skin-page-art);
}

html.dark .login .el-login-footer {
  color: rgba(255, 246, 236, 0.82);
}

/* 装饰皮肤的艺术图明暗不一：页脚收成半透明深色药丸，保证小字可读 */
html[data-skin]:not([data-skin='default']) .el-login-footer {
  width: auto;
  left: 50%;
  bottom: 10px;
  transform: translateX(-50%);
  padding: 0 14px;
  border-radius: var(--ms-radius-pill);
  background: rgba(0, 0, 0, 0.58);
  color: rgba(255, 255, 255, 0.96);
}

@media (max-width: 640px) {
  html[data-skin]:not([data-skin='default']) .login {
    background-image: var(--ms-skin-mobile-art);
  }

  .login .login-mark img {
    width: 40px;
    height: 40px;
  }
}
</style>
