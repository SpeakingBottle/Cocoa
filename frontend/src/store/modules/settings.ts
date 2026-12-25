import defaultSettings from '@/settings'
import { useColorMode } from '@vueuse/core'
import { useDynamicTitle } from '@/utils/dynamicTitle'
import { handleThemeStyle } from '@/utils/theme'
import { applySkin, getSkin, readStoredSkin, storeSkin, type SkinKey } from '@/config/skins'

/** 外观模式：auto=跟随系统，light=浅色，dark=深色 */
export type ThemeColorMode = 'auto' | 'light' | 'dark'

/**
 * 三态外观模式。`modes` 把 light 映射成空类名：项目的暗色样式全部挂在 `html.dark` 上，
 * 不需要 `html.light`；`store` 保存的是用户选择（含 auto），`value` 是当前实际生效的档位。
 */
const colorMode = useColorMode({
  initialValue: 'auto',
  storageKey: 'vueuse-color-scheme',
  modes: { auto: '', light: '', dark: 'dark' }
})

const { sideTheme, showSettings, navType, fixedHeader, sidebarLogo, dynamicTitle, footerVisible, footerContent } = defaultSettings

const storageSetting = JSON.parse(localStorage.getItem('layout-setting') || '{}') || {}

// 皮肤先于主题色初始化：选择了非默认皮肤时，主色以皮肤定义为准（皮肤就是一个整体外观，
// 不允许旧布局缓存里的自定义主题色把主色拆开）；默认皮肤才回落到旧的 layout-setting。
const storedSkin = readStoredSkin()
const skinPrimary = getSkin(storedSkin).primary

interface SettingsState {
  title: string
  theme: string
  skin: SkinKey
  sideTheme: string
  showSettings: boolean
  navType: number
  fixedHeader: boolean
  sidebarLogo: boolean
  dynamicTitle: boolean
  footerVisible: boolean
  footerContent: string
}

const useSettingsStore = defineStore(
  'settings',
  {
    state: (): SettingsState => ({
      title: '',
      theme: storedSkin === 'default' ? (storageSetting.theme || skinPrimary) : skinPrimary,
      skin: storedSkin,
      sideTheme: storageSetting.sideTheme || sideTheme,
      showSettings: showSettings,
      navType: storageSetting.navType === undefined ? navType : storageSetting.navType,
      fixedHeader: storageSetting.fixedHeader === undefined ? fixedHeader : storageSetting.fixedHeader,
      sidebarLogo: storageSetting.sidebarLogo === undefined ? sidebarLogo : storageSetting.sidebarLogo,
      dynamicTitle: storageSetting.dynamicTitle === undefined ? dynamicTitle : storageSetting.dynamicTitle,
      footerVisible: storageSetting.footerVisible === undefined ? footerVisible : storageSetting.footerVisible,
      footerContent: footerContent
    }),
    getters: {
      /** 当前实际生效的是否深色（跟随系统时随系统偏好变化） */
      isDark: () => colorMode.value === 'dark',
      /** 用户选择的外观模式（auto / light / dark） */
      colorModePreference: (): ThemeColorMode => colorMode.store.value as ThemeColorMode
    },
    actions: {
      // 修改布局设置
      changeSetting(data: { key: string; value: any }) {
        const { key, value } = data
        if (this.hasOwnProperty(key)) {
          (this as any)[key] = value
        }
      },
      // 设置网页标题
      setTitle(title: string) {
        this.title = title
        useDynamicTitle()
      },
      /**
       * 切换皮肤：样式变量 + 主色 + 本机记忆一起更新。
       *
       * 主色仍走 handleThemeStyle（而不是直接写 CSS 变量）：暗色模式下
       * `--el-color-primary-light-*` 要按暗色基色重算，否则会白底白字。
       */
      setSkin(key: SkinKey) {
        const def = applySkin(key)
        this.skin = def.key
        storeSkin(def.key)
        this.theme = def.primary
        handleThemeStyle(def.primary)
      },
      /**
       * 设置外观模式：`auto` 跟随系统 / `light` 浅色 / `dark` 深色。
       *
       * 写入的是用户选择（storageKey 由 vueuse 持久化），`html.dark` 类名由 useColorMode
       * 在下一个微任务里落地；主色的浅色系列要按落类后的实际明暗重算，因此必须等 nextTick。
       */
      setColorMode(mode: ThemeColorMode) {
        if (this.colorModePreference === mode) {
          return
        }
        colorMode.store.value = mode
        nextTick(() => {
          handleThemeStyle(this.theme)
        })
      },
      /** 布尔入口（旧调用方 / 二态场景）：true=深色、false=浅色 */
      setDark(value: boolean) {
        this.setColorMode(value ? 'dark' : 'light')
      },
      // 切换暗黑模式
      toggleTheme() {
        this.setDark(!this.isDark)
      }
    }
  })

export default useSettingsStore
