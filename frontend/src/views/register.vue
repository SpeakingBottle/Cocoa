<template>
  <div class="register">
    <el-form ref="registerRef" :model="registerForm" :rules="registerRules" class="register-form">
      <h3 class="title">{{ title }}</h3>
      <el-form-item prop="username">
        <el-input
          v-model="registerForm.username"
          type="text"
          size="large"
          maxlength="30"
          auto-complete="off"
          placeholder="工号"
        >
          <template #prefix><svg-icon icon-class="user" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="password" :rules="registerPwdValidator">
        <el-input
          v-model="registerForm.password"
          type="password"
          size="large" 
          auto-complete="off"
          placeholder="密码"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="confirmPassword">
        <el-input
          v-model="registerForm.confirmPassword"
          type="password"
          size="large" 
          auto-complete="off"
          placeholder="确认密码"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="code" v-if="captchaEnabled">
        <el-input
          size="large" 
          v-model="registerForm.code"
          auto-complete="off"
          placeholder="验证码"
          style="width: 63%"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="validCode" class="el-input__icon input-icon" /></template>
        </el-input>
        <div class="register-code">
          <img :src="codeUrl" @click="getCode" class="register-code-img"/>
        </div>
      </el-form-item>
      <el-form-item style="width:100%;">
        <el-button
          :loading="loading"
          size="large" 
          type="primary"
          style="width:100%;"
          @click.prevent="handleRegister"
        >
          <span v-if="!loading">注 册</span>
          <span v-else>注 册 中...</span>
        </el-button>
        <div style="float: right;">
          <router-link class="link-type" :to="'/login'">使用已有工号登录</router-link>
        </div>
      </el-form-item>
    </el-form>
    <!--  底部  -->
    <div class="el-register-footer">
      <span>{{ footerContent }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ElMessageBox } from "element-plus"
import { getCodeImg, register } from "@/api/login"
import defaultSettings from '@/settings'
import { usePasswordRule } from "@/utils/passwordRule"
import type { RegisterForm } from '@/types/api/login'

const title = import.meta.env.VITE_APP_TITLE
const footerContent = defaultSettings.footerContent
const router = useRouter()
const proxy = getCurrentInstance()!.proxy!
const { registerPwdValidator } = usePasswordRule()

const registerForm = ref<RegisterForm>({
  username: "",
  password: "",
  confirmPassword: "",
  code: "",
  uuid: ""
})

const equalToPassword = (rule: any, value: string, callback: (error?: Error) => void): void => {
  if (registerForm.value.password !== value) {
    callback(new Error("两次输入的密码不一致"))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, trigger: "blur", message: "请输入您的工号" },
    { min: 1, max: 30, message: "工号长度必须介于 1 和 30 之间", trigger: "blur" }
  ],
  confirmPassword: [
    { required: true, trigger: "blur", message: "请再次输入您的密码" },
    { required: true, validator: equalToPassword, trigger: "blur" }
  ],
  code: [{ required: true, trigger: "change", message: "请输入验证码" }]
}

const codeUrl = ref<string>("")
const loading = ref<boolean>(false)
const captchaEnabled = ref<boolean>(true)

function handleRegister(): void {
  proxy.$refs.registerRef.validate((valid: boolean) => {
    if (valid) {
      loading.value = true
      const payload: RegisterForm = { ...registerForm.value, username: registerForm.value.username.trim() }
      register(payload).then(() => {
        const username = payload.username
        ElMessageBox.alert("恭喜你，您的工号 " + username + " 注册成功！", "系统提示", {
          type: "success",
        }).then(() => {
          router.push("/login")
        }).catch(() => {})
      }).catch(() => {
        loading.value = false
        if (captchaEnabled.value) {
          getCode()
        }
      })
    }
  })
}

function getCode(): void {
  getCodeImg().then(res => {
    captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled
    if (captchaEnabled.value) {
      codeUrl.value = "data:image/gif;base64," + res.img
      registerForm.value.uuid = res.uuid
    }
  })
}

getCode()
</script>

<style lang='scss' scoped>
/* 注册页与登录页同口径：单卡居中，背景沿用清透雾光底 / 当前皮肤柔光背景。 */
.register {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  padding: 16px;
  box-sizing: border-box;
  background-color: #eef1f6;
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

.register-form {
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

.register-code {
  width: 33%;
  height: 40px;
  float: right;
  margin-left: auto;

  img {
    cursor: pointer;
    vertical-align: middle;
  }
}

.register-code-img {
  height: 40px;
  padding-left: 12px;
}

.el-register-footer {
  height: 40px;
  line-height: 40px;
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  text-align: center;
  font-size: 12px;
  letter-spacing: 0.04em;
  color: rgba(51, 65, 85, 0.72);
  pointer-events: none;
  z-index: 1;
}
</style>

<!-- 皮肤 / 明暗取决于根元素 html 状态，单独放非 scoped 样式块，选择器只命中注册页。 -->
<style lang="scss">
/* 注册页与登录页共用同一份皮肤背景；暗色装饰皮肤由 --ms-skin-page-art 自动取暗色图，不叠遮罩。 */
html[data-skin]:not([data-skin='default']) .register {
  background-image: var(--ms-skin-page-art);
  background-position: center;
  background-size: cover;
}

/* 默认皮肤暗色档：压一层中性深蓝灰，页脚改为浅色小字。 */
html.dark .register {
  background-color: #0f172a;
  background-image: linear-gradient(rgba(15, 23, 42, 0.72), rgba(15, 23, 42, 0.84)),
    url('../assets/images/login-mousse.svg');
}

html.dark .register .el-register-footer {
  color: rgba(241, 245, 249, 0.84);
}

html[data-skin]:not([data-skin='default']) .el-register-footer {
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
  html[data-skin]:not([data-skin='default']) .register {
    background-image: var(--ms-skin-mobile-art);
  }
}
</style>
