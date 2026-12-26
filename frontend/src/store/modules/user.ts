import router from '@/router'
import cache from '@/plugins/cache'
import { ElMessageBox } from 'element-plus'
import { login, logout, getInfo } from '@/api/login'
import { getToken, setToken, removeToken } from '@/utils/auth'
import { isHttp, isEmpty } from '@/utils/validate'
import useLockStore from '@/store/modules/lock'
import defAva from '@/assets/images/profile.jpg'

interface UserState {
  token: string | undefined
  id: string | number
  name: string
  nickName: string
  avatar: string
  roles: string[]
  permissions: string[]
}

const useUserStore = defineStore('user', {
  state: (): UserState => ({
    token: getToken(),
    id: '',
    name: '',
    nickName: '',
    avatar: '',
    roles: [],
    permissions: []
  }),
  actions: {
    /** 账号密码登录，成功后保存本地凭证并解除锁屏状态。 */
    login(userInfo: { username: string; password: string; code: string; uuid: string }) {
      const username = userInfo.username.trim()
      return new Promise<void>((resolve, reject) => {
        login(username, userInfo.password, userInfo.code, userInfo.uuid)
          .then((res) => {
            setToken(res.token)
            this.token = res.token
            useLockStore().unlockScreen()
            resolve()
          })
          .catch((error) => reject(error))
      })
    },
    /** 获取当前用户、角色与权限集合。 */
    getInfo() {
      return new Promise<any>((resolve, reject) => {
        getInfo()
          .then((res) => {
            const user = res.user
            let avatar = user.avatar || ''
            if (!isHttp(avatar)) {
              avatar = isEmpty(avatar) ? defAva : import.meta.env.VITE_APP_BASE_API + avatar
            }
            if (res.roles && res.roles.length > 0) {
              this.roles = res.roles
              this.permissions = res.permissions
            } else {
              this.roles = ['ROLE_DEFAULT']
            }
            this.id = user.userId || ''
            this.name = user.employeeId || ''
            this.nickName = user.nickName || ''
            this.avatar = avatar
            cache.session.set('pwrChrtype', res.pwdChrtype || '')
            // 原生安全提示：初始密码或过期密码引导到个人中心修改
            if (res.isDefaultModifyPwd) {
              ElMessageBox.confirm('您的密码还是初始密码，请修改密码！', '安全提示', {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
              })
                .then(() => router.push({ name: 'Profile', params: { activeTab: 'resetPwd' } }))
                .catch(() => {})
            }
            if (!res.isDefaultModifyPwd && res.isPasswordExpired) {
              ElMessageBox.confirm('您的密码已过期，请尽快修改密码！', '安全提示', {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
              })
                .then(() => router.push({ name: 'Profile', params: { activeTab: 'resetPwd' } }))
                .catch(() => {})
            }
            resolve(res)
          })
          .catch((error) => reject(error))
      })
    },
    /** 仅本地退出：通知服务端注销会话；即使网络失败也清理浏览器凭证。 */
    logOut() {
      return new Promise<void>((resolve) => {
        logout()
          .catch(() => {})
          .finally(() => {
            this.token = ''
            this.roles = []
            this.permissions = []
            removeToken()
            resolve()
          })
      })
    }
  }
})

export default useUserStore
