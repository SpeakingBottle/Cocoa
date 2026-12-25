<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑工单' : '新建工单'"
    width="640px"
    top="7vh"
    append-to-body
    :close-on-click-modal="false"
    :close-on-press-escape="!submitting"
    :show-close="!submitting"
    class="ticket-form-dialog"
    @closed="handleClosed"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="92px" class="ticket-form" status-icon>
      <el-alert
        v-if="formError"
        class="ticket-form__alert"
        :title="formError"
        type="error"
        :closable="false"
        show-icon
      />

      <el-row :gutter="18">
        <el-col v-if="isEdit" :span="24">
          <el-form-item label="工单编号">
            <el-input :model-value="ticket?.ticketNo || '—'" readonly disabled class="ticket-no-input" />
          </el-form-item>
        </el-col>

        <el-col :span="24">
          <el-form-item label="工单标题" prop="title">
            <el-input
              v-model="form.title"
              maxlength="120"
              show-word-limit
              clearable
              placeholder="用一句话概括问题或诉求"
              :disabled="submitting"
            />
          </el-form-item>
        </el-col>

        <el-col :span="24">
          <el-form-item label="工单类型" prop="ticketType">
            <el-select
              v-model="form.ticketType"
              placeholder="请选择工单类型"
              :disabled="isEdit || submitting"
              class="ticket-select"
            >
              <el-option v-for="item in demo_ticket_type" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
            <p v-if="isEdit" class="ticket-field-hint">工单类型提交后不可修改</p>
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="优先级" prop="priority">
            <el-select v-model="form.priority" placeholder="请选择优先级" :disabled="submitting" class="ticket-select">
              <el-option v-for="item in demo_ticket_priority" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="期望日期" prop="expectedDate">
            <el-date-picker
              v-model="form.expectedDate"
              type="date"
              value-format="YYYY-MM-DD"
              format="YYYY-MM-DD"
              placeholder="选填，不早于今天"
              :disabled-date="disabledDate"
              :disabled="submitting"
              class="ticket-date"
            />
          </el-form-item>
        </el-col>

        <el-col :span="24">
          <el-form-item label="问题描述" prop="description">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="6"
              maxlength="2000"
              show-word-limit
              resize="vertical"
              placeholder="请描述背景、现象与期望结果（1–2000 字）"
              :disabled="submitting"
            />
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>

    <template #footer>
      <div class="ticket-dialog-footer">
        <span v-if="isEdit" class="ticket-dialog-footer__note">仅可修改标题、优先级、期望日期与描述</span>
        <span v-else class="ticket-dialog-footer__note">提交后状态为“待受理”</span>
        <div class="ticket-dialog-footer__actions">
          <el-button :disabled="submitting" @click="visible = false">取 消</el-button>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            {{ isEdit ? '保存修改' : '提交工单' }}
          </el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, nextTick, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import { createTicket, updateTicket } from '@/api/demo/ticket'
import { useDict } from '@/utils/dict'
import type { DemoTicketVo } from '@/types'

defineOptions({ name: 'TicketFormDialog' })

const props = defineProps<{
  modelValue: boolean
  mode: 'create' | 'edit'
  ticket?: DemoTicketVo | null
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'success', mode: 'create' | 'edit'): void
}>()

const { demo_ticket_type, demo_ticket_priority } = useDict('demo_ticket_type', 'demo_ticket_priority')

interface TicketFormModel {
  title: string
  ticketType: string
  priority: string
  expectedDate: string
  description: string
}

const formRef = ref<FormInstance>()
const submitting = ref(false)
const formError = ref('')
const form = reactive<TicketFormModel>({
  title: '',
  ticketType: '',
  priority: 'medium',
  expectedDate: '',
  description: ''
})

const visible = computed({
  get: () => props.modelValue,
  set: (value: boolean) => emit('update:modelValue', value)
})
const isEdit = computed(() => props.mode === 'edit')

function requiredTrimmed(label: string, max: number) {
  return (_rule: unknown, value: string, callback: (error?: Error) => void) => {
    const text = (value || '').trim()
    if (!text) callback(new Error(`${label}不能为空`))
    else if (text.length > max) callback(new Error(`${label}不能超过 ${max} 个字符`))
    else callback()
  }
}

const rules: FormRules = {
  title: [{ required: true, validator: requiredTrimmed('工单标题', 120), trigger: ['blur', 'change'] }],
  ticketType: [{ required: true, message: '请选择工单类型', trigger: 'change' }],
  priority: [{ required: true, message: '请选择优先级', trigger: 'change' }],
  description: [{ required: true, validator: requiredTrimmed('问题描述', 2000), trigger: ['blur', 'change'] }]
}

function pad(n: number): string {
  return String(n).padStart(2, '0')
}

function localDateText(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

/** 新建不允许选过去；编辑时允许保留未改动的历史期望日期。 */
function disabledDate(time: Date): boolean {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  if (time.getTime() >= today.getTime()) return false
  return !(isEdit.value && props.ticket?.expectedDate && localDateText(time) === props.ticket.expectedDate)
}

function initialize(): void {
  formError.value = ''
  submitting.value = false
  if (props.mode === 'edit' && props.ticket) {
    form.title = props.ticket.title || ''
    form.ticketType = props.ticket.ticketType || ''
    form.priority = props.ticket.priority || 'medium'
    form.expectedDate = props.ticket.expectedDate || ''
    form.description = props.ticket.description || ''
  } else {
    form.title = ''
    form.ticketType = ''
    form.priority = 'medium'
    form.expectedDate = ''
    form.description = ''
  }
  nextTick(() => formRef.value?.clearValidate())
}

watch(
  () => props.modelValue,
  (open) => {
    if (open) initialize()
  },
  { immediate: true }
)

function handleClosed(): void {
  formRef.value?.clearValidate()
  formError.value = ''
}

async function handleSubmit(): Promise<void> {
  if (submitting.value) return
  formError.value = ''
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  const expectedDate = form.expectedDate || null
  if (expectedDate) {
    const today = localDateText(new Date())
    const unchanged = isEdit.value && expectedDate === props.ticket?.expectedDate
    if (expectedDate < today && !unchanged) {
      formError.value = '期望完成日期不得早于今天'
      return
    }
  }

  submitting.value = true
  try {
    const common = {
      title: form.title.trim(),
      priority: form.priority,
      expectedDate,
      description: form.description.trim()
    }
    if (isEdit.value) {
      if (!props.ticket) throw new Error('缺少待编辑的工单信息')
      await updateTicket(props.ticket.ticketId, common)
      ElMessage.success('修改成功')
    } else {
      const res = await createTicket({ ...common, ticketType: form.ticketType })
      ElMessage.success(`提交成功，工单编号 ${res.data?.ticketNo || ''}`)
    }
    emit('success', props.mode)
    visible.value = false
  } catch (error) {
    formError.value = error instanceof Error ? error.message : '操作失败，请稍后重试'
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.ticket-form__alert {
  margin-bottom: 16px;
}

.ticket-select,
.ticket-date {
  width: 100%;
}

.ticket-field-hint {
  margin: 4px 0 0;
  font-size: 12px;
  line-height: 1.5;
  color: var(--el-text-color-secondary);
}

.ticket-form :deep(.el-form-item__content) {
  min-width: 0;
}

.ticket-form :deep(.el-textarea__inner) {
  line-height: 1.75;
}

.ticket-no-input :deep(.el-input__inner) {
  font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
  letter-spacing: 0.02em;
}

.ticket-dialog-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;

  &__note {
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }

  &__actions {
    display: inline-flex;
    gap: 8px;
    margin-left: auto;
  }
}

@media (max-width: 640px) {
  .ticket-form :deep(.el-col) {
    max-width: 100%;
    flex: 0 0 100%;
  }
}
</style>
