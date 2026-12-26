<template>
  <el-drawer
    v-model="visible"
    title="工单详情"
    direction="rtl"
    :size="drawerSize"
    append-to-body
    class="ticket-detail-drawer"
    @closed="handleClosed"
  >
    <div v-loading="loading" element-loading-text="正在加载工单详情" class="detail-body">
      <!-- 加载失败：保留抽屉并允许重试，403/404 直接显示服务端原因 -->
      <div v-if="!loading && errorText" class="detail-error" role="alert">
        <span class="detail-error__icon"><el-icon><WarningFilled /></el-icon></span>
        <p class="detail-error__title">暂时无法显示工单详情</p>
        <p class="detail-error__text">{{ errorText }}</p>
        <el-button :icon="Refresh" @click="loadDetail">重新加载</el-button>
      </div>

      <template v-else-if="detail && ticket">
        <!-- 身份区：编号、状态、标题 -->
        <header class="detail-hero">
          <div class="detail-hero__top">
            <span class="detail-hero__no">{{ ticket.ticketNo }}</span>
            <span class="ms-cell-status">
              <DictTag :options="demo_ticket_status" :value="ticket.status" />
            </span>
          </div>
          <h3 class="detail-hero__title">{{ ticket.title }}</h3>
          <p class="detail-hero__meta">
            <span>申请人 <strong>{{ ticket.applicantName || '—' }}</strong></span>
            <i aria-hidden="true" />
            <span>受理人 <strong>{{ ticket.handlerName || '—' }}</strong></span>
            <i aria-hidden="true" />
            <span>提交于 {{ ticket.createTime || '—' }}</span>
          </p>
        </header>

        <section class="detail-section" aria-labelledby="ticket-basic-title">
          <h4 id="ticket-basic-title" class="detail-section__title">基本信息</h4>
          <el-descriptions :column="2" border class="detail-desc">
            <el-descriptions-item label="工单编号">
              <span class="mono">{{ ticket.ticketNo }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="当前状态">
              <DictTag :options="demo_ticket_status" :value="ticket.status" />
            </el-descriptions-item>
            <el-descriptions-item label="工单类型">
              <DictTag :options="demo_ticket_type" :value="ticket.ticketType" />
            </el-descriptions-item>
            <el-descriptions-item label="优先级">
              <DictTag :options="demo_ticket_priority" :value="ticket.priority" />
            </el-descriptions-item>
            <el-descriptions-item label="申请人">{{ ticket.applicantName || '—' }}</el-descriptions-item>
            <el-descriptions-item label="受理人">{{ ticket.handlerName || '—' }}</el-descriptions-item>
            <el-descriptions-item label="期望完成日期">{{ ticket.expectedDate || '—' }}</el-descriptions-item>
            <el-descriptions-item label="提交时间">{{ ticket.createTime || '—' }}</el-descriptions-item>
            <el-descriptions-item label="最近更新">{{ ticket.updateTime || '—' }}</el-descriptions-item>
            <el-descriptions-item label="最近更新人">{{ ticket.updateByName || ticket.updateBy || '—' }}</el-descriptions-item>
          </el-descriptions>
        </section>

        <section class="detail-section" aria-labelledby="ticket-desc-title">
          <h4 id="ticket-desc-title" class="detail-section__title">问题描述</h4>
          <div class="detail-description">{{ ticket.description || '—' }}</div>
        </section>

        <section class="detail-section" aria-labelledby="ticket-timeline-title">
          <h4 id="ticket-timeline-title" class="detail-section__title">
            流转记录
            <span class="detail-section__count">{{ detail.logs.length }} 条</span>
          </h4>
          <el-timeline v-if="detail.logs.length" class="detail-timeline">
            <el-timeline-item
              v-for="log in detail.logs"
              :key="log.logId"
              :timestamp="log.createTime"
              placement="top"
              :type="timelineType(log.action)"
              :hollow="log.action === 'submit'"
            >
              <div class="timeline-card">
                <div class="timeline-card__head">
                  <strong class="timeline-card__action">{{ actionLabel(log.action) }}</strong>
                  <span v-if="log.fromStatus" class="timeline-card__flow">
                    {{ statusLabel(log.fromStatus) }}
                    <el-icon><ArrowRight /></el-icon>
                    {{ statusLabel(log.toStatus) }}
                  </span>
                  <span v-else class="timeline-card__flow">进入 {{ statusLabel(log.toStatus) }}</span>
                </div>
                <p v-if="log.remark" class="timeline-card__remark">{{ log.remark }}</p>
                <div class="timeline-card__meta">
                  <el-icon><User /></el-icon>
                  <span>{{ log.operatorName || '—' }}</span>
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
          <MousseEmpty v-else description="暂无流转记录" />
        </section>
      </template>

      <div v-else class="detail-placeholder" aria-hidden="true" />
    </div>

    <template #footer>
      <div class="detail-footer">
        <div class="detail-footer__actions">
          <el-button
            v-for="item in actions"
            :key="item.key"
            :type="item.type"
            :plain="item.plain"
            :icon="item.icon"
            @click="handleAction(item.key)"
          >
            {{ item.label }}
          </el-button>
        </div>
        <el-button @click="visible = false">关 闭</el-button>
      </div>
    </template>
  </el-drawer>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useWindowSize } from '@vueuse/core'
import type { Component } from 'vue'
import { ArrowRight, CircleCheck, CloseBold, Edit, Finished, Refresh, RefreshLeft, User, WarningFilled } from '@element-plus/icons-vue'
import DictTag from '@/components/DictTag/index.vue'
import MousseEmpty from '@/components/MousseEmpty/index.vue'
import { getTicket } from '@/api/demo/ticket'
import { useDict } from '@/utils/dict'
import auth from '@/plugins/auth'
import useUserStore from '@/store/modules/user'
import type { DemoTicketActionKey, DemoTicketDetailVo } from '@/types'

defineOptions({ name: 'TicketDetailDrawer' })

const props = defineProps<{
  modelValue: boolean
  ticketId: string | null
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'edit', ticket: NonNullable<DemoTicketDetailVo['ticket']>): void
  (e: 'action', payload: { action: DemoTicketActionKey; ticket: NonNullable<DemoTicketDetailVo['ticket']> }): void
}>()

const { demo_ticket_type, demo_ticket_priority, demo_ticket_status, demo_ticket_action } = useDict(
  'demo_ticket_type',
  'demo_ticket_priority',
  'demo_ticket_status',
  'demo_ticket_action'
)

const { width } = useWindowSize()
const drawerSize = computed(() => (width.value > 0 && width.value <= 768 ? '100%' : '680px'))
const userStore = useUserStore()
const detail = ref<DemoTicketDetailVo | null>(null)
const loading = ref(false)
const errorText = ref('')
let requestSeq = 0

const visible = computed({
  get: () => props.modelValue,
  set: (value: boolean) => emit('update:modelValue', value)
})
const ticket = computed(() => detail.value?.ticket || null)

/** 与服务端 DemoTicketPolicy 同口径，仅控制按钮是否展示；真正边界在接口。 */
const actions = computed<DetailAction[]>(() => {
  const current = ticket.value
  if (!current) return []
  const uid = String(userStore.id ?? '')
  const isAdmin = uid === '1' || userStore.roles.includes('admin')
  const isApplicant = !!uid && String(current.applicantId) === uid
  const isOwnerHandler = !!uid && String(current.handlerId) === uid
  const pending = current.status === 'pending'
  const processing = current.status === 'processing'
  const result: DetailAction[] = []
  // 编辑严格限申请人本人，管理员身份不放宽
  if (auth.hasPermi('demo:ticket:edit') && pending && isApplicant) {
    result.push({ key: 'edit', label: '编辑', type: 'primary', plain: true, icon: Edit })
  }
  if (auth.hasPermi('demo:ticket:cancel') && pending && (isApplicant || isAdmin)) {
    result.push({ key: 'cancel', label: '取消', type: 'warning', plain: true, icon: RefreshLeft })
  }
  if (auth.hasPermi('demo:ticket:accept') && pending) {
    result.push({ key: 'accept', label: '受理', type: 'primary', plain: false, icon: CircleCheck })
  }
  if (auth.hasPermi('demo:ticket:reject') && pending) {
    result.push({ key: 'reject', label: '驳回', type: 'danger', plain: true, icon: CloseBold })
  }
  if (auth.hasPermi('demo:ticket:complete') && processing && (isAdmin || isOwnerHandler)) {
    result.push({ key: 'complete', label: '完成', type: 'success', plain: false, icon: Finished })
  }
  return result
})

interface DetailAction {
  key: 'edit' | DemoTicketActionKey
  label: string
  type: 'primary' | 'warning' | 'danger' | 'success'
  plain: boolean
  icon: Component
}

function optionLabel(options: Array<{ label: string; value: string | number }> | undefined, value?: string | null): string {
  if (value === undefined || value === null || value === '') return '—'
  return options?.find((item) => String(item.value) === String(value))?.label || String(value)
}

function statusLabel(value: string): string {
  return optionLabel(demo_ticket_status.value, value)
}

function actionLabel(value: string): string {
  return optionLabel(demo_ticket_action.value, value)
}

function timelineType(action: string): 'primary' | 'success' | 'warning' | 'danger' | 'info' {
  if (action === 'complete') return 'success'
  if (action === 'reject') return 'danger'
  if (action === 'cancel') return 'info'
  return 'primary'
}

async function loadDetail(): Promise<void> {
  if (!props.ticketId) {
    detail.value = null
    errorText.value = '缺少工单编号'
    return
  }
  const seq = ++requestSeq
  loading.value = true
  errorText.value = ''
  try {
    const res = await getTicket(props.ticketId)
    if (seq !== requestSeq) return
    if (!res.data) throw new Error('工单不存在或已不可用')
    detail.value = res.data
  } catch (error) {
    if (seq !== requestSeq) return
    detail.value = null
    errorText.value = error instanceof Error ? error.message : '加载失败，请稍后重试'
  } finally {
    if (seq === requestSeq) loading.value = false
  }
}

function handleAction(key: DetailAction['key']): void {
  const current = ticket.value
  if (!current) return
  if (key === 'edit') emit('edit', current)
  else emit('action', { action: key, ticket: current })
}

function handleClosed(): void {
  requestSeq++
  loading.value = false
  detail.value = null
  errorText.value = ''
}

watch(
  [() => props.modelValue, () => props.ticketId],
  ([open]) => {
    if (open) loadDetail()
  }
)

/** 父组件在编辑或动作成功后调用，重新拉取详情与时间线。 */
function reload(): void {
  if (props.modelValue) loadDetail()
}

defineExpose({ reload })
</script>

<style lang="scss" scoped>
.detail-body {
  min-height: 320px;
}

.detail-hero {
  padding: 2px 0 20px;
  border-bottom: 1px solid var(--el-border-color-lighter);

  &__top {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px 12px;
  }

  &__no {
    font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.03em;
    color: var(--el-color-primary);
  }

  &__title {
    margin: 12px 0 0;
    font-size: 19px;
    font-weight: 600;
    line-height: 1.5;
    color: var(--el-text-color-primary);
    overflow-wrap: anywhere;
  }

  &__meta {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px 10px;
    margin: 12px 0 0;
    font-size: 12px;
    line-height: 1.6;
    color: var(--el-text-color-secondary);

    strong {
      font-weight: 500;
      color: var(--el-text-color-regular);
    }

    i {
      width: 3px;
      height: 3px;
      border-radius: var(--ms-radius-circle);
      background: var(--el-text-color-placeholder);
    }
  }
}

.detail-section {
  margin-top: 24px;

  &__title {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 0 0 12px;
    padding-left: 10px;
    border-left: 3px solid var(--el-color-primary);
    font-size: 14px;
    font-weight: 600;
    line-height: 1.4;
    color: var(--el-text-color-primary);
  }

  &__count {
    font-size: 12px;
    font-weight: 400;
    color: var(--el-text-color-secondary);
  }
}

.detail-desc {
  :deep(.el-descriptions__label) {
    width: 104px;
    color: var(--el-text-color-secondary);
    font-weight: 500;
    white-space: nowrap;
  }

  :deep(.el-descriptions__content) {
    color: var(--el-text-color-primary);
    overflow-wrap: anywhere;
  }
}

.mono {
  font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
  letter-spacing: 0.02em;
}

.detail-description {
  min-height: 72px;
  padding: 14px 16px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-md);
  background: var(--el-fill-color-lighter);
  font-size: 14px;
  line-height: 1.85;
  color: var(--el-text-color-primary);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  word-break: break-word;
}

.detail-timeline {
  margin-top: 6px;
  padding-left: 2px;

  :deep(.el-timeline-item__timestamp) {
    font-size: 12px;
    color: var(--el-text-color-secondary);
    font-variant-numeric: tabular-nums;
  }
}

.timeline-card {
  padding: 12px 14px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-md);
  background: var(--el-bg-color);
  box-shadow: 0 1px 2px rgba(16, 40, 80, 0.03);

  &__head {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px 10px;
  }

  &__action {
    font-size: 14px;
    font-weight: 600;
    color: var(--el-text-color-primary);
  }

  &__flow {
    display: inline-flex;
    align-items: center;
    gap: 3px;
    padding: 2px 8px;
    border-radius: var(--ms-radius-pill);
    background: var(--el-fill-color-light);
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }

  &__remark {
    margin: 9px 0 0;
    padding: 8px 10px;
    border-radius: var(--ms-radius-sm);
    background: var(--el-fill-color-lighter);
    font-size: 13px;
    line-height: 1.75;
    color: var(--el-text-color-regular);
    white-space: pre-wrap;
    overflow-wrap: anywhere;
  }

  &__meta {
    display: flex;
    align-items: center;
    gap: 5px;
    margin-top: 9px;
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }
}

.detail-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 320px;
  padding: 24px;
  text-align: center;

  &__icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 52px;
    height: 52px;
    border-radius: var(--ms-radius-circle);
    background: var(--el-color-warning-light-9);
    color: var(--el-color-warning);
    font-size: 26px;
  }

  &__title {
    margin: 14px 0 0;
    font-size: 15px;
    font-weight: 600;
    color: var(--el-text-color-primary);
  }

  &__text {
    max-width: 360px;
    margin: 6px 0 16px;
    font-size: 13px;
    line-height: 1.7;
    color: var(--el-text-color-secondary);
  }
}

.detail-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;

  &__actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
}

@media (max-width: 640px) {
  .detail-desc :deep(.el-descriptions__body) {
    overflow-x: auto;
  }
}
</style>
