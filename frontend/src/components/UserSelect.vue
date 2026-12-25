<template>
  <el-select
    v-model="innerValue"
    :multiple="multiple"
    :clearable="clearable"
    :disabled="disabled"
    :loading="loading"
    :placeholder="placeholder"
    :no-data-text="noDataText"
    :style="{ width }"
    filterable
    remote
    reserve-keyword
    remote-show-suffix
    :remote-method="onRemote"
    @change="handleChange"
    @visible-change="handleVisibleChange"
  >
    <!-- 必须给 #empty 插槽：remote 且「输入为空 + 无候选」时 el-select 的面板展开条件里含 slots.empty，
         没有该插槽面板根本不展开，提示文案永远看不到（点开像没反应）；
         「未搜索过」与「搜索过但无匹配」语义不同，用两个文案区分 -->
    <template #empty>
      <p class="ms-user-select__empty">{{ searched ? noDataText : emptyText }}</p>
    </template>
    <el-option v-for="u in options" :key="String(u.userId ?? '')" :label="optionLabel(u)" :value="u.userId ?? ''"
               :disabled="optionDisabled ? optionDisabled(u) : false" />
  </el-select>
</template>

<script setup lang="ts">
/**
 * 慕斯通用用户选择器：远程搜索单选 / 多选，不内置任何业务过滤。
 * 1. 只有输入非空关键字才请求候选，空关键字清空候选并保留已选回显；
 * 2. 候选由宿主通过 fetchUsers 注入，组件负责竞态丢弃、加载态与展示；
 * 3. 已选项通过 seed 注入，避免 el-select 找不到标签时直接显示 user_id；
 * 4. 标签统一为「昵称 + 账号」，缺一项回退另一项，都缺时显示「用户#id」。
 */
export interface UserOption {
  userId?: number | string | null
  nickName?: string | null
  userName?: string | null
}

const props = withDefaults(defineProps<{
  modelValue?: any
  /** 按关键字远程拉取候选；空关键字由组件拦截，不会调用到这里 */
  fetchUsers: (keyword: string) => Promise<UserOption[]>
  multiple?: boolean
  /** 已选人员的回显行：不参与搜索，只保证选中项显示成「昵称+工号」而不是裸 user_id */
  seed?: UserOption[]
  placeholder?: string
  /** 未搜索过时的面板提示 */
  emptyText?: string
  /** 搜索过但没有匹配时的面板提示 */
  noDataText?: string
  clearable?: boolean
  disabled?: boolean
  width?: string
  /** 可选：按宿主规则置灰某个候选；缺省全部可选 */
  optionDisabled?: (user: UserOption) => boolean
  /** 可选：在统一标签后追加宿主注记；缺省不加 */
  labelSuffix?: (user: UserOption) => string
}>(), {
  modelValue: undefined,
  multiple: false,
  seed: () => [],
  placeholder: '输入昵称或账号搜索',
  emptyText: '输入昵称或账号搜索',
  noDataText: '无匹配用户',
  clearable: true,
  disabled: false,
  width: '100%',
  optionDisabled: undefined,
  labelSuffix: undefined,
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: any): void
  (e: 'change', value: any): void
}>()

/** 多选下 el-select 要求数组，宿主传 undefined 时兜成空数组免得告警 */
const innerValue = computed({
  get: () => (props.multiple ? (props.modelValue ?? []) : props.modelValue),
  set: (value: any) => emit('update:modelValue', value),
})

const loading = ref<boolean>(false)
/** 是否已按关键字搜过——决定空面板提示走「请输入搜索」还是「无匹配人员」 */
const searched = ref<boolean>(false)
/** 本次搜索的候选（不含 seed） */
const results = ref<UserOption[]>([])
/** 请求序号：非响应式，仅用于丢弃过期响应（慢请求回来后不得覆盖后一次搜索结果） */
let reqSeq = 0

/** seed 在前、搜索结果在后，按 userId 去重——已选人员永远在候选里，选中标签不会因再次搜索而失效 */
const options = computed<UserOption[]>(() => {
  const merged: UserOption[] = []
  const seen = new Set<string>()
  for (const user of [...props.seed, ...results.value]) {
    const id = user?.userId
    if (id === undefined || id === null || id === '') continue
    const key = String(id)
    if (seen.has(key)) continue
    seen.add(key)
    merged.push(user)
  }
  return merged
})

/** 远程搜索入口：空关键字直接清空候选（点开输入框不显示全部人员列表） */
async function onRemote(keyword: string) {
  const kw = (keyword || '').trim()
  if (!kw) {
    // 序号自增让在途请求作废——否则慢响应回来会把清空的候选又灌回去
    reqSeq += 1
    results.value = []
    searched.value = false
    loading.value = false
    return
  }
  const mySeq = ++reqSeq
  loading.value = true
  try {
    // 宿主未提供 fetchUsers 时退化为只有回显候选，不抛错。
    const list = props.fetchUsers ? await props.fetchUsers(kw) : []
    if (mySeq !== reqSeq) return
    results.value = list || []
    searched.value = true
  } catch {
    // 搜索失败不弹自定义提示（axios 拦截器已提示）；只保留 seed，避免已选人员消失
    if (mySeq === reqSeq) {
      results.value = []
      searched.value = true
    }
  } finally {
    if (mySeq === reqSeq) loading.value = false
  }
}

function handleChange(value: any) {
  emit('change', value)
}

/** 面板收起即清空搜索候选：弹窗反复打开时不会残留上一次的搜索结果，
 *  再次点开只看到已选回显（seed）——否则「上一次搜过的人」会在空关键字下又被铺出来 */
function handleVisibleChange(visible: boolean) {
  if (visible) return
  reqSeq += 1          // 在途搜索一并作废
  results.value = []
  searched.value = false
  loading.value = false
}

/** 统一标签：昵称 + 账号，缺一项回退另一项，都缺回退「用户#id」。 */
function userLabel(user: UserOption) {
  const nick = (user?.nickName || '').trim()
  const account = (user?.userName || '').trim()
  if (nick && account && nick !== account) return nick + account
  return nick || account || `用户#${user?.userId ?? ''}`
}

/** 候选标签 = 统一标签 + 宿主附加注记。 */
function optionLabel(user: UserOption) {
  const suffix = props.labelSuffix ? props.labelSuffix(user) : ''
  return suffix ? userLabel(user) + suffix : userLabel(user)
}
</script>

<style scoped>
.ms-user-select__empty {
  margin: 0;
  color: var(--el-text-color-secondary);
  font-size: 13px;
}
</style>
