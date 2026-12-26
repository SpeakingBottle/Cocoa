<template>
  <div class="app-container ticket-page ms-page ms-list-page">
    <!-- 业务页与质量审核系统同构：页面级主操作收进报头右上角，列表页不设工具栏、刷新与列设置 -->
    <MoussePageHeader description="演示列表筛选、状态流转与角色权限的示例模块">
      <template #actions>
        <el-button v-hasPermi="['demo:ticket:add']" type="primary" :icon="Plus" @click="openCreate">新建工单</el-button>
      </template>
    </MoussePageHeader>

    <!-- 筛选带：统一网格栅格，动作按钮在末尾右对齐；条件保存在页面内，不跨路由持久化 -->
    <el-form
      ref="queryFormRef"
      :model="queryParams"
      class="ms-filter-form"
      label-width="90px"
      @submit.prevent="handleQuery"
    >
      <el-form-item label="工单编号" prop="ticketNo">
        <el-input
          v-model="queryParams.ticketNo"
          placeholder="请输入工单编号"
          clearable
          @keyup.enter="handleQuery"
        />
      </el-form-item>
      <el-form-item label="标题" prop="title">
        <el-input
          v-model="queryParams.title"
          placeholder="请输入标题关键字"
          clearable
          @keyup.enter="handleQuery"
        />
      </el-form-item>
      <el-form-item label="类型" prop="ticketType">
        <el-select v-model="queryParams.ticketType" placeholder="全部类型" clearable>
          <el-option v-for="item in demo_ticket_type" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="优先级" prop="priority">
        <el-select v-model="queryParams.priority" placeholder="全部优先级" clearable>
          <el-option v-for="item in demo_ticket_priority" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="状态" prop="status">
        <el-select v-model="queryParams.status" placeholder="全部状态" clearable>
          <el-option v-for="item in demo_ticket_status" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="提交时间" prop="dateRange">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          value-format="YYYY-MM-DD"
          format="YYYY-MM-DD"
          range-separator="-"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        />
      </el-form-item>
      <div class="ms-filter-actions">
        <el-button type="primary" :icon="Search" :loading="loading" @click="handleQuery">搜索</el-button>
        <el-button :icon="Refresh" @click="resetQuery">重置</el-button>
      </div>
    </el-form>

    <div v-if="loadError" class="ticket-load-error" role="alert">
      <el-icon><WarningFilled /></el-icon>
      <span>{{ loadError }}</span>
      <el-button link type="primary" @click="getList">重试</el-button>
    </div>

    <!-- 列表直接使用公共列表页的卡片表格、吸顶表头与分页留白，不再另起一套外观 -->
    <el-table
      ref="tableRef"
      v-loading="loading"
      :data="ticketList"
      row-key="ticketId"
      element-loading-text="正在加载工单列表"
      @sort-change="handleSortChange"
    >
      <template #empty>
        <div class="ticket-empty">
          <MousseEmpty v-if="!loading" :description="emptyDescription" />
          <el-button v-if="!loading && hasActiveFilters" plain @click="resetQuery">重置筛选</el-button>
        </div>
      </template>

      <el-table-column label="工单编号" min-width="176" fixed="left" align="center">
        <template #default="{ row }">
          <el-button v-if="canQuery" link type="primary" class="ticket-no-btn" @click="openDetail(row)">
            {{ row.ticketNo }}
          </el-button>
          <span v-else class="ticket-no-text">{{ row.ticketNo }}</span>
        </template>
      </el-table-column>
      <el-table-column label="标题" prop="title" min-width="210" align="center" show-overflow-tooltip>
        <template #default="{ row }">
          <span class="ticket-title-cell">{{ row.title }}</span>
        </template>
      </el-table-column>
      <el-table-column label="类型" width="106" align="center">
        <template #default="{ row }">
          <DictTag :options="demo_ticket_type" :value="row.ticketType" />
        </template>
      </el-table-column>
      <el-table-column label="优先级" width="96" align="center">
        <template #default="{ row }">
          <DictTag :options="demo_ticket_priority" :value="row.priority" />
        </template>
      </el-table-column>
      <el-table-column label="状态" width="108" align="center" class-name="ms-cell-status">
        <template #default="{ row }">
          <DictTag :options="demo_ticket_status" :value="row.status" />
        </template>
      </el-table-column>
      <el-table-column label="申请人" prop="applicantName" min-width="150" align="center" show-overflow-tooltip sortable="custom">
        <template #default="{ row }">{{ row.applicantName || '—' }}</template>
      </el-table-column>
      <el-table-column label="受理人" prop="handlerName" min-width="140" align="center" show-overflow-tooltip sortable="custom">
        <template #default="{ row }">{{ row.handlerName || '—' }}</template>
      </el-table-column>
      <el-table-column label="期望完成日期" prop="expectedDate" width="148" align="center" sortable="custom">
        <template #default="{ row }">{{ row.expectedDate || '—' }}</template>
      </el-table-column>
      <el-table-column label="创建时间" prop="createTime" width="180" align="center" sortable="custom">
        <template #default="{ row }">{{ row.createTime || '—' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="300" fixed="right" align="center">
        <template #default="{ row }">
          <div v-if="rowActions(row).length" class="ticket-actions">
            <el-button
              v-for="item in visibleActions(row)"
              :key="item.key"
              class="ms-operation-btn"
              size="small"
              link
              :type="item.type"
              :icon="item.icon"
              @click="handleRowAction(item.key, row)"
            >
              {{ item.label }}
            </el-button>
            <el-dropdown
              v-if="overflowActions(row).length"
              trigger="click"
              @command="(command: string) => handleRowAction(command as RowActionKey, row)"
            >
              <el-button class="ms-operation-btn" size="small" link type="primary">
                更多
                <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item v-for="item in overflowActions(row)" :key="item.key" :command="item.key">
                    <el-icon><component :is="item.icon" /></el-icon>
                    {{ item.label }}
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
          <span v-else class="ticket-actions__none">—</span>
        </template>
      </el-table-column>
    </el-table>

    <pagination
      v-show="total > 0"
      :total="total"
      v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize"
      :page-sizes="[10, 20, 50, 100]"
      @pagination="getList"
    />

    <!-- 新建 / 编辑：新建提交后回第一页；编辑只提交允许字段 -->
    <TicketFormDialog
      v-model="formVisible"
      :mode="formMode"
      :ticket="formTicket"
      @success="handleFormSuccess"
    />

    <!-- 详情抽屉：编辑与动作成功后刷新详情时间线，同时刷新列表 -->
    <TicketDetailDrawer
      ref="detailRef"
      v-model="detailVisible"
      :ticket-id="selectedTicketId"
      @edit="openEdit"
      @action="handleDetailAction"
    />

    <!-- 流转动作：受理确认，取消 / 驳回 / 完成填写对应原因或说明 -->
    <TicketActionDialog
      v-model="actionVisible"
      :action="actionKey"
      :ticket="actionTicket"
      @success="handleActionSuccess"
      @refresh="handleActionRefresh"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import type { Component } from 'vue'
import type { FormInstance } from 'element-plus'
import {
  ArrowDown,
  CircleCheck,
  CloseBold,
  Edit,
  Finished,
  Plus,
  Refresh,
  RefreshLeft,
  Search,
  View,
  WarningFilled
} from '@element-plus/icons-vue'
import MoussePageHeader from '@/components/MoussePageHeader/index.vue'
import MousseEmpty from '@/components/MousseEmpty/index.vue'
import DictTag from '@/components/DictTag/index.vue'
import TicketFormDialog from './components/TicketFormDialog.vue'
import TicketDetailDrawer from './components/TicketDetailDrawer.vue'
import TicketActionDialog from './components/TicketActionDialog.vue'
import { getTicket, listTicket } from '@/api/demo/ticket'
import { useDict } from '@/utils/dict'
import { useMousseTableSort } from '@/utils/tableSort'
import auth from '@/plugins/auth'
import useUserStore from '@/store/modules/user'
import type {
  DemoTicketActionKey,
  DemoTicketQuery,
  DemoTicketVo
} from '@/types'

defineOptions({ name: 'DemoTicketList' })

type RowActionKey = 'view' | 'edit' | DemoTicketActionKey

interface RowAction {
  key: RowActionKey
  label: string
  type: 'primary' | 'warning' | 'danger' | 'success'
  icon: Component
}

const { demo_ticket_type, demo_ticket_priority, demo_ticket_status } = useDict(
  'demo_ticket_type',
  'demo_ticket_priority',
  'demo_ticket_status'
)

const userStore = useUserStore()
const queryFormRef = ref<FormInstance>()
const loading = ref(false)
const loadError = ref('')
const ticketList = ref<DemoTicketVo[]>([])
const total = ref(0)
const dateRange = ref<string[]>([])

const queryParams = reactive<DemoTicketQuery>({
  pageNum: 1,
  pageSize: 10,
  ticketNo: undefined,
  title: undefined,
  ticketType: undefined,
  priority: undefined,
  status: undefined
})

const canQuery = computed(() => auth.hasPermi('demo:ticket:query'))

const hasActiveFilters = computed(() => {
  return Boolean(
    (queryParams.ticketNo && queryParams.ticketNo.trim()) ||
      (queryParams.title && queryParams.title.trim()) ||
      queryParams.ticketType ||
      queryParams.priority ||
      queryParams.status ||
      dateRange.value.length === 2
  )
})
const emptyDescription = computed(() => (hasActiveFilters.value ? '没有符合条件的工单' : '暂无数据'))

function buildQuery(): DemoTicketQuery {
  return {
    ...queryParams,
    ticketNo: queryParams.ticketNo?.trim() || undefined,
    title: queryParams.title?.trim() || undefined,
    beginDate: dateRange.value[0] || undefined,
    endDate: dateRange.value[1] || undefined
  }
}

async function getList(): Promise<void> {
  loading.value = true
  loadError.value = ''
  try {
    const res = await listTicket(buildQuery())
    ticketList.value = res.rows || []
    total.value = Number(res.total || 0)
  } catch (error) {
    ticketList.value = []
    total.value = 0
    loadError.value = error instanceof Error && error.message ? error.message : '列表加载失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

const { tableRef, handleSortChange, resetSort } = useMousseTableSort(queryParams, getList)

function handleQuery(): void {
  queryParams.pageNum = 1
  getList()
}

function resetQuery(): void {
  Object.assign(queryParams, {
    pageNum: 1,
    ticketNo: undefined,
    title: undefined,
    ticketType: undefined,
    priority: undefined,
    status: undefined
  })
  dateRange.value = []
  resetSort()
  nextTick(() => queryFormRef.value?.clearValidate())
  getList()
}

/**
 * 行操作展示规则与后端 DemoTicketPolicy 保持同口径，仅优化体验，不替代接口校验。
 * - 编辑严格限申请人本人（管理员也不放宽）；
 * - 取消为申请人本人或管理员；受理、驳回为具备对应权限的待受理工单；
 * - 完成为处理中且当前用户是受理人，管理员可代办。
 */
function rowActions(row: DemoTicketVo): RowAction[] {
  const uid = String(userStore.id ?? '')
  const isAdmin = uid === '1' || userStore.roles.includes('admin')
  const isApplicant = !!uid && String(row.applicantId) === uid
  const isOwnerHandler = !!uid && String(row.handlerId) === uid
  const pending = row.status === 'pending'
  const processing = row.status === 'processing'
  const actions: RowAction[] = []

  if (auth.hasPermi('demo:ticket:query')) {
    actions.push({ key: 'view', label: '查看', type: 'primary', icon: View })
  }
  if (auth.hasPermi('demo:ticket:edit') && pending && isApplicant) {
    actions.push({ key: 'edit', label: '编辑', type: 'primary', icon: Edit })
  }
  if (auth.hasPermi('demo:ticket:cancel') && pending && (isApplicant || isAdmin)) {
    actions.push({ key: 'cancel', label: '取消', type: 'warning', icon: RefreshLeft })
  }
  if (auth.hasPermi('demo:ticket:accept') && pending) {
    actions.push({ key: 'accept', label: '受理', type: 'primary', icon: CircleCheck })
  }
  if (auth.hasPermi('demo:ticket:reject') && pending) {
    actions.push({ key: 'reject', label: '驳回', type: 'danger', icon: CloseBold })
  }
  if (auth.hasPermi('demo:ticket:complete') && processing && (isAdmin || isOwnerHandler)) {
    actions.push({ key: 'complete', label: '完成', type: 'success', icon: Finished })
  }
  return actions
}

/** 超过 3 个操作时只展示前 3 个，其余收进“更多”下拉，避免操作列换行。 */
function visibleActions(row: DemoTicketVo): RowAction[] {
  const actions = rowActions(row)
  return actions.length > 3 ? actions.slice(0, 3) : actions
}

function overflowActions(row: DemoTicketVo): RowAction[] {
  const actions = rowActions(row)
  return actions.length > 3 ? actions.slice(3) : []
}

// ------------------------------ 详情抽屉 ------------------------------
const detailVisible = ref(false)
const selectedTicketId = ref<string | null>(null)
const detailRef = ref<InstanceType<typeof TicketDetailDrawer>>()

function openDetail(row: DemoTicketVo): void {
  selectedTicketId.value = row.ticketId
  detailVisible.value = true
}

function handleDetailAction(payload: { action: DemoTicketActionKey; ticket: DemoTicketVo }): void {
  openAction(payload.action, payload.ticket)
}

// ------------------------------ 新建 / 编辑 ------------------------------
const formVisible = ref(false)
const formMode = ref<'create' | 'edit'>('create')
const formTicket = ref<DemoTicketVo | null>(null)

function openCreate(): void {
  formMode.value = 'create'
  formTicket.value = null
  formVisible.value = true
}

/** 编辑需要完整描述字段：来自详情时已带全文，列表行则重新取一次详情。 */
async function openEdit(ticket: DemoTicketVo): Promise<void> {
  let target = ticket
  if (ticket.description === undefined || ticket.description === null) {
    try {
      const res = await getTicket(ticket.ticketId)
      if (!res.data?.ticket) return
      target = res.data.ticket
    } catch {
      return
    }
  }
  formMode.value = 'edit'
  formTicket.value = target
  formVisible.value = true
}

function handleFormSuccess(mode: 'create' | 'edit'): void {
  if (mode === 'create') queryParams.pageNum = 1
  getList()
  if (mode === 'edit') detailRef.value?.reload()
}

// ------------------------------ 流转动作 ------------------------------
const actionVisible = ref(false)
const actionKey = ref<DemoTicketActionKey | null>(null)
const actionTicket = ref<DemoTicketVo | null>(null)

function openAction(action: DemoTicketActionKey, ticket: DemoTicketVo): void {
  actionKey.value = action
  actionTicket.value = ticket
  actionVisible.value = true
}

function handleRowAction(key: RowActionKey, row: DemoTicketVo): void {
  if (key === 'view') openDetail(row)
  else if (key === 'edit') openEdit(row)
  else openAction(key, row)
}

function handleActionSuccess(_action: DemoTicketActionKey): void {
  getList()
  detailRef.value?.reload()
}

/** 409 状态冲突或 404 后，关闭动作弹窗并刷新详情与列表，避免继续基于过期状态操作。 */
function handleActionRefresh(): void {
  getList()
  detailRef.value?.reload()
}


onMounted(() => {
  getList()
})
</script>

<style lang="scss" scoped>
/* 列表外观全部来自 assets/styles/ms.scss 的公共列表页规则；
   这里只保留示例工单特有的等宽编号、错误提示与操作列对齐。 */

.ticket-load-error {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  padding: 10px 14px;
  border: 1px solid var(--el-color-danger-light-7);
  border-radius: var(--ms-radius-md);
  background: var(--el-color-danger-light-9);
  font-size: 13px;
  color: var(--el-color-danger);

  .el-button {
    margin-left: auto;
  }
}

.ticket-no-btn {
  height: auto;
  padding: 0;
  font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: -0.01em;
  font-variant-numeric: tabular-nums;
}

.ticket-no-text {
  font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
  font-size: 13px;
  color: var(--el-text-color-regular);
}

.ticket-actions {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-wrap: nowrap;
  white-space: nowrap;

  :deep(.el-dropdown) {
    margin-left: 8px;
  }

  &__none {
    color: var(--el-text-color-placeholder);
  }
}

.ticket-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-bottom: 12px;
}
</style>
