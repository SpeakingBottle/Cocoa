import { createApp } from 'vue'
import Cookies from 'js-cookie'

import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import 'element-plus/theme-chalk/dark/css-vars.css'
import locale from 'element-plus/es/locale/lang/zh-cn'

import '@/assets/styles/index.scss'

import App from './App.vue'
import store from './store'
import router from './router'
import directive from './directive'
import plugins from './plugins'
import { download } from '@/utils/request'

// 若依原生 SVG 功能图标（94 个，沿用上游）
import 'virtual:svg-icons-register'
import SvgIcon from '@/components/SvgIcon/index.vue'
import elementIcons from '@/components/SvgIcon/svgicon'

import './permission'

import { useDict } from '@/utils/dict'
import { getConfigKey } from '@/api/system/config'
import { parseTime, resetForm, addDateRange, handleTree, selectDictLabel, selectDictLabels } from '@/utils/ruoyi'
import { applySkin, readStoredSkin } from '@/config/skins'
import { mousseLoading } from '@/directive/mousseLoading'

import Pagination from '@/components/Pagination/index.vue'
import Editor from '@/components/Editor/index.vue'
import FileUpload from '@/components/FileUpload/index.vue'
import ImageUpload from '@/components/ImageUpload/index.vue'
import ImagePreview from '@/components/ImagePreview/index.vue'
import DictTag from '@/components/DictTag/index.vue'
import MousseEmpty from '@/components/MousseEmpty/index.vue'

const app = createApp(App)

// 挂载前先落皮肤，避免首屏先闪默认外观；主色由 App.vue 在 store 就绪后应用。
applySkin(readStoredSkin())

app.config.globalProperties.useDict = useDict
app.config.globalProperties.download = download
app.config.globalProperties.parseTime = parseTime
app.config.globalProperties.resetForm = resetForm
app.config.globalProperties.handleTree = handleTree
app.config.globalProperties.addDateRange = addDateRange
app.config.globalProperties.getConfigKey = getConfigKey
app.config.globalProperties.selectDictLabel = selectDictLabel
app.config.globalProperties.selectDictLabels = selectDictLabels

app.component('DictTag', DictTag)
app.component('MousseEmpty', MousseEmpty)
app.component('Pagination', Pagination)
app.component('FileUpload', FileUpload)
app.component('ImageUpload', ImageUpload)
app.component('ImagePreview', ImagePreview)
app.component('Editor', Editor)

app.use(router)
app.use(store)
app.use(plugins)
app.use(elementIcons)
app.component('svg-icon', SvgIcon)

directive(app)

// @ts-ignore Element Plus 选项类型在自动导入声明之外
app.use(ElementPlus, { locale, size: Cookies.get('size') || 'default' })

// 必须在 Element Plus 之后覆盖 loading 指令，呈现一笔慕斯波纹动效。
// Element Plus 全局安装时已注册同名 v-loading；先移除其内部指令条目再注册，避免开发态重复注册警告。
const appContext = (app as unknown as { _context?: { directives?: Record<string, unknown> } })._context
if (appContext?.directives) {
  delete appContext.directives.loading
}
app.directive('loading', mousseLoading)

app.mount('#app')
