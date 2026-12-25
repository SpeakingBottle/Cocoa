<template>
  <el-dialog
    v-model="visible"
    :title="dialogTitle"
    width="500px"
    append-to-body
    :close-on-click-modal="false"
    :close-on-press-escape="!submitting"
    :show-close="!submitting"
    class="ticket-action-dialog"
    @closed="handleClosed"
  >
    <template v-if="ticket">
      <div class="action-confirm" :class="`action-confirm--${action}`">
        <span class="action-confirm__icon" aria-hidden="true">
          <el-icon><component :is="actionIcon" /></el-icon>
        </span>
        <div class="action-confirm__text">
          <h4>{{ confirmTitle }}</h4>
          <p>{{ confirmDesc }}</p>
          <div class="action-confirm__ticket">
            <span>{{ ticket.ticketNo }}</span>
            <span class="action-confirm__ticket-title">{{ ticket.title }}</span>
          </div>
        </div>
      </div>

      <div v-if="showRemark" class="action-remark">
        <label class="action-remark__label" for="ticket-action-remark">
          {{ remarkLabel }}
          <span v-if="remarkRequired" class="required-mark" aria-hidden="true">*</span>
          <span v-else class="optional-mark">选填</span>
        </label>
        <el-input
          id="ticket-action-remark"
          v-model="remark"
          type="textarea"
          :rows="4"
          maxlength="500"
          show-word-limit
          resize="vertical"
          :placeholder="remarkPlaceholder"
          :disabled="submitting"
          :class="{ 'is-invalid': !!remarkError }"
          @input="remarkError = ''"
        />
        <p v-if="remarkError" class="action-field-error" role="alert">{{ remarkError }}</p>
      </div>

      <el-alert
        v-if="errorMessage"
        class="action-api-error"
        :title="errorMessage"
        type="error"
        :closable="false"
        show-icon
      />
    </template>

    <template #footer>
      <div class="action-footer">
        <el-button :disabled="submitting" @click="visible = false">取 消</el-button>
        <el-button :type="confirmButtonType" :loading="submitting" @click="handleSubmit">
          {{ submitting ? '处理中…' : confirmButtonLabel }}
        </el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import type { Component } from 'vue'
import { CircleCheck, CloseBold, RefreshLeft, WarningFilled } from '@element-plus/icons-vue'
import { acceptTicket, cancelTicket, completeTicket, rejectTicket } from '@/api/demo/ticket'
import type { DemoTicketActionKey, DemoTicketVo } from '@/types'

defineOptions({ name: 'TicketActionDialog' })

const props = defineProps<{
  modelValue: boolean
  action: DemoTicketActionKey | null
  ticket: DemoTicketVo | null
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'success', action: DemoTicketActionKey): void
  /** 409 等状态已变化：调用方刷新详情与列表。 */
  (e: 'refresh'): void
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (value: boolean) => emit('update:modelValue', value)
})

const remark = ref('')
const remarkError = ref('')
const errorMessage = ref('')
const submitting = ref(false)

interface Meta {
  title: string
  confirmTitle: string
  confirmDesc: string
  button: string
  buttonType: 'primary' | 'warning' | 'danger' | 'success'
  icon: Component
  success: string
}

const META: Record<DemoTicketActionKey, Meta> = {
  accept: {
    title: '受理工单',
    confirmTitle: '确认受理这张工单？',
    confirmDesc: '受理后，受理人将记为当前用户，工单进入“处理中”，随后可由受理人完成。',
    button: '确认受理',
    buttonType: 'primary',
    icon: CircleCheck,
    success: '已受理'
  },
  cancel: {
    title: '取消工单',
    confirmTitle: '确认取消这张工单？',
    confirmDesc: '取消后工单进入终态“已取消”，不能恢复；如已受理或被驳回则不能取消。',
    button: '确认取消',
    buttonType: 'warning',
    icon: RefreshLeft,
    success: '已取消'
  },
  reject: {
    title: '驳回工单',
    confirmTitle: '确认驳回这张工单？',
    confirmDesc: '驳回后工单进入终态“已驳回”，不能恢复；请填写清晰的原因，方便申请人理解。',
    button: '确认驳回',
    buttonType: 'danger',
    icon: CloseBold,
    success: '已驳回'
  },
  complete: {
    title: '完成工单',
    confirmTitle: '确认完成这张工单？',
    confirmDesc: '完成后工单进入终态“已完成”，可在流转时间线中查看完成说明。',
    button: '确认完成',
    buttonType: 'success',
    icon: CircleCheck,
    success: '已完成'
  }
}

const FALLBACK_META: Meta = {
  title: '工单操作',
  confirmTitle: '确认执行该操作？',
  confirmDesc: '操作提交后将按工单状态规则处理。',
  button: '确认',
  buttonType: 'primary',
  icon: WarningFilled,
  success: '操作成功'
}

const meta = computed<Meta>(() => (props.action && META[props.action]) || FALLBACK_META)
const dialogTitle = computed(() => meta.value.title)
const confirmTitle = computed(() => meta.value.confirmTitle)
const confirmDesc = computed(() => meta.value.confirmDesc)
const confirmButtonType = computed(() => meta.value.buttonType)
const confirmButtonLabel = computed(() => meta.value.button)
const actionIcon = computed(() => meta.value.icon)

const remarkRequired = computed(() => props.action === 'reject')
const showRemark = computed(() => props.action === 'cancel' || props.action === 'reject' || props.action === 'complete')
const remarkLabel = computed(() => {
  if (props.action === 'reject') return '驳回原因'
  if (props.action === 'complete') return '完成说明'
  return '取消原因'
})
const remarkPlaceholder = computed(() => {
  if (props.action === 'reject') return '请填写驳回原因（1–500 字，必填）'
  if (props.action === 'complete') return '可补充处理结果或验证情况（选填，最多 500 字）'
  return '可填写取消原因（选填，最多 500 字）'
})

watch(
  () => props.modelValue,
  (open) => {
    if (open) {
      remark.value = ''
      remarkError.value = ''
      errorMessage.value = ''
      submitting.value = false
    }
  },
  { immediate: true }
)

function handleClosed(): void {
  remarkError.value = ''
  errorMessage.value = ''
}

function validateRemark(): boolean {
  const text = remark.value.trim()
  if (props.action === 'reject' && !text) {
    remarkError.value = '驳回原因不能为空'
    return false
  }
  if (text.length > 500) {
    remarkError.value = `${remarkLabel.value}不能超过 500 个字符`
    return false
  }
  remarkError.value = ''
  return true
}

async function handleSubmit(): Promise<void> {
  if (submitting.value) return
  const action = props.action
  const ticket = props.ticket
  if (!action || !ticket) {
    errorMessage.value = '缺少工单信息，请刷新后重试'
    return
  }
  if (showRemark.value && !validateRemark()) return

  const text = remark.value.trim()
  const payload = text ? { remark: text } : {}
  errorMessage.value = ''
  submitting.value = true
  try {
    if (action === 'accept') await acceptTicket(ticket.ticketId)
    else if (action === 'cancel') await cancelTicket(ticket.ticketId, payload)
    else if (action === 'reject') await rejectTicket(ticket.ticketId, { remark: text })
    else await completeTicket(ticket.ticketId, payload)
    ElMessage.success(meta.value.success)
    emit('success', action)
    visible.value = false
  } catch (error) {
    const failure = error as Error & { code?: number }
    if (failure.code === 409) {
      // 状态已被其他操作改变：关闭对话框并让父级刷新详情与列表，展示最新状态。
      ElMessage.warning(failure.message || '工单状态已变更，已为你刷新')
      emit('refresh')
      visible.value = false
    } else if (failure.code === 404) {
      errorMessage.value = failure.message || '工单不存在或已不可用'
      emit('refresh')
    } else {
      errorMessage.value = failure.message || '操作失败，请稍后重试'
    }
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.action-confirm {
  display: flex;
  align-items: flex-start;
  gap: 14px;

  &__icon {
    flex: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    border-radius: var(--ms-radius-circle);
    font-size: 21px;
    background: var(--el-color-primary-light-9);
    color: var(--el-color-primary);
  }

  &--cancel &__icon {
    background: var(--el-color-warning-light-9);
    color: var(--el-color-warning);
  }

  &--reject &__icon {
    background: var(--el-color-danger-light-9);
    color: var(--el-color-danger);
  }

  &--complete &__icon {
    background: var(--el-color-success-light-9);
    color: var(--el-color-success);
  }

  &__text {
    min-width: 0;

    h4 {
      margin: 1px 0 0;
      font-size: 15px;
      font-weight: 600;
      line-height: 1.5;
      color: var(--el-text-color-primary);
    }

    p {
      margin: 4px 0 0;
      font-size: 13px;
      line-height: 1.7;
      color: var(--el-text-color-regular);
    }
  }

  &__ticket {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px 10px;
    margin-top: 10px;
    padding: 8px 10px;
    border-radius: var(--ms-radius-sm);
    background: var(--el-fill-color-light);
    font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }

  &__ticket-title {
    font-family: var(--el-font-family);
    color: var(--el-text-color-primary);
    overflow-wrap: anywhere;
  }
}

.action-remark {
  margin-top: 18px;

  &__label {
    display: flex;
    align-items: center;
    gap: 4px;
    margin-bottom: 8px;
    font-size: 13px;
    font-weight: 500;
    color: var(--el-text-color-regular);
  }
}

.required-mark {
  color: var(--el-color-danger);
}

.optional-mark {
  margin-left: 4px;
  font-size: 12px;
  font-weight: 400;
  color: var(--el-text-color-secondary);
}

.action-remark :deep(.el-textarea__inner) {
  line-height: 1.7;
}

.action-remark :deep(.is-invalid .el-textarea__inner) {
  box-shadow: 0 0 0 1px var(--el-color-danger) inset;
}

.action-field-error {
  margin: 4px 0 0;
  font-size: 12px;
  line-height: 1.5;
  color: var(--el-color-danger);
}

.action-api-error {
  margin-top: 14px;
}

.action-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
