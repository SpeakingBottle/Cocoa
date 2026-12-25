<template>
  <div class="register">
    <el-form ref="registerRef" :model="registerForm" :rules="registerRules" class="register-form">
      <h3 class="title">{{ title }}</h3>
      <el-form-item prop="username">
        <el-input 
          v-model="registerForm.username" 
          type="text" 
          size="large" 
          auto-complete="off" 
          placeholder="账号"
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
          <router-link class="link-type" :to="'/login'">使用已有账户登录</router-link>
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
    { required: true, trigger: "blur", message: "请输入您的账号" },
    { min: 2, max: 20, message: "用户账号长度必须介于 2 和 20 之间", trigger: "blur" }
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
      register(registerForm.value).then(() => {
        const username = registerForm.value.username
        ElMessageBox.alert("<font color='red'>恭喜你，您的账号 " + username + " 注册成功！</font>", "系统提示", {
          dangerouslyUseHTMLString: true,
          type: "success",
        }).then(() => {
          router.push("/login")
        }).catch(() => {})
      }).catch(() => {
        loading.value = false
        if (captchaEnabled) {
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
/* 注册页沿用慕斯原创分层背景与磨砂表单卡；后台关闭注册时不展示登录页入口。 */
.register {
  position: relative;
  isolation: isolate;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  height: 100%;
  overflow: auto;
  box-sizing: border-box;
  padding: 40px 16px 28px;
  background-color: #fff6ec;
  background-image: url('../assets/images/login-mousse.svg');
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
}

.title {
  margin: 0 auto 24px;
  text-align: center;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', 'SimSun', serif;
  font-size: 28px;
  font-weight: 700;
  letter-spacing: 0.14em;
  color: #3b2a26;
}

.register-form {
  position: relative;
  z-index: 1;
  width: 404px;
  max-width: 100%;
  box-sizing: border-box;
  padding: 30px 34px 26px;
  border: 1px solid rgba(255, 255, 255, 0.72);
  border-radius: var(--ms-radius-lg);
  background: rgba(255, 252, 248, 0.8);
  backdrop-filter: blur(26px) saturate(135%);
  -webkit-backdrop-filter: blur(26px) saturate(135%);
  box-shadow: 0 2px 6px rgba(126, 69, 43, 0.06), 0 24px 60px rgba(126, 69, 43, 0.17);

  :deep(.el-form-item) {
    margin-bottom: 20px;
  }

  :deep(.el-input__wrapper) {
    min-height: 42px;
    border-radius: var(--ms-radius-md);
    background: rgba(255, 255, 255, 0.72);
  }

  .el-button {
    height: 44px;
    border-radius: var(--ms-radius-md);
    font-weight: 600;
  }
}

.input-icon {
  width: 16px;
  height: 16px;
  color: #b08b77;
}

.register-tip {
  font-size: 13px;
  line-height: 1.7;
  text-align: left;
  color: #8c6f62;
}

.register-code {
  flex: 0 0 112px;
  width: 112px;
  height: 42px;
  overflow: hidden;
  border-radius: var(--ms-radius-md);
  border: 1px solid rgba(138, 98, 77, 0.2);
  background: rgba(255, 255, 255, 0.8);
  cursor: pointer;
}

.register-code-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.register-form :deep(.el-form-item .el-form-item__content) {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0 10px;
}

.register-form :deep(.el-form-item .el-form-item__content > .el-input) {
  flex: 1 1 180px;
}

.register-form :deep(.el-form-item .el-form-item__content > .el-button) {
  flex: 1 1 100%;
  width: 100%;
}

.el-register-footer {
  position: relative;
  z-index: 1;
  margin-top: 22px;
  text-align: center;
  font-size: 12px;
  line-height: 20px;
  letter-spacing: 0.04em;
  color: rgba(59, 42, 38, 0.64);
}

html.dark .register {
  background-color: #1b1310;
  background-image: linear-gradient(rgba(24, 15, 12, 0.68), rgba(24, 15, 12, 0.78)),
    url('../assets/images/login-mousse.svg');
}

html.dark .title {
  color: #fff6ec;
}

html.dark .register-form {
  border-color: rgba(255, 255, 255, 0.1);
  background: rgba(27, 22, 21, 0.78);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.24), 0 28px 70px rgba(0, 0, 0, 0.44);

  :deep(.el-input__wrapper) {
    background: rgba(255, 255, 255, 0.055);
  }

  :deep(.el-input__inner) {
    color: #fff6ec;
  }
}

html.dark .input-icon,
html.dark .register-tip {
  color: rgba(255, 236, 216, 0.68);
}

html.dark .el-register-footer {
  color: rgba(255, 246, 236, 0.58);
}

html.dark .register-code {
  border-color: rgba(255, 236, 216, 0.16);
  background: rgba(255, 255, 255, 0.82);
}

html[data-skin]:not([data-skin='default']) .register {
  background-image: var(--ms-skin-page-art);
  background-position: center;
  background-size: cover;
}

html.dark[data-skin]:not([data-skin='default']) .register {
  background-image: linear-gradient(rgba(12, 10, 12, 0.38), rgba(12, 10, 12, 0.48)), var(--ms-skin-art, var(--ms-skin-page-art));
}

html[data-skin]:not([data-skin='default']) .register-form {
  box-shadow: 0 1px 2px rgba(16, 40, 80, 0.06), 0 18px 44px rgba(16, 40, 80, 0.16);
}

html.dark[data-skin]:not([data-skin='default']) .register-form {
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3), 0 20px 48px rgba(0, 0, 0, 0.45);
}

@media (max-width: 640px) {
  .register {
    justify-content: flex-start;
    padding-top: 28px;
  }

  .register-form {
    padding: 26px 22px 22px;
  }

  html[data-skin]:not([data-skin='default']) .register {
    background-image: var(--ms-skin-mobile-art);
  }
}
</style>
