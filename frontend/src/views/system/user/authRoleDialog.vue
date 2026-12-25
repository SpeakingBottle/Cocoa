<template>
  <!-- 分配角色弹窗：由用户管理页打开，替代原来的独立路由页 -->
  <el-dialog
    v-model="visible"
    title="分配角色"
    width="min(760px, 94vw)"
    top="8vh"
    append-to-body
    :close-on-click-modal="false"
    @closed="reset"
  >
    <el-form label-width="80px">
      <el-row>
        <el-col :span="12">
          <el-form-item label="用户昵称">
            <el-input v-model="user.nickName" disabled />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="登录账号">
            <el-input v-model="user.userName" disabled />
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>

    <el-table
      ref="roleTableRef"
      v-loading="loading"
      :data="pagedRoles"
      :row-key="getRowKey"
      max-height="420"
      @row-click="clickRow"
      @selection-change="handleSelectionChange"
    >
      <template #empty>
        <MousseEmpty description="暂无数据" />
      </template>
      <el-table-column label="序号" width="55" type="index" align="center">
        <template #default="scope">
          <span>{{ (pageNum - 1) * pageSize + scope.$index + 1 }}</span>
        </template>
      </el-table-column>
      <el-table-column type="selection" :reserve-selection="true" :selectable="checkSelectable" width="55" />
      <el-table-column label="角色编号" align="center" prop="roleId" width="90" />
      <el-table-column label="角色名称" align="center" prop="roleName" min-width="120" />
      <el-table-column label="权限字符" align="center" prop="roleKey" min-width="120" />
      <el-table-column label="创建时间" align="center" prop="createTime" width="160">
        <template #default="scope">
          <span>{{ parseTime(scope.row.createTime) }}</span>
        </template>
      </el-table-column>
    </el-table>

    <pagination
      v-show="total > pageSize"
      :total="total"
      v-model:page="pageNum"
      v-model:limit="pageSize"
    />

    <template #footer>
      <div class="dialog-footer">
        <el-button type="primary" :loading="submitting" @click="submitForm">确 定</el-button>
        <el-button @click="visible = false">取 消</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { getAuthRole, updateAuthRole } from "@/api/system/user"
import type { SysRole } from '@/types/api/system/role'
import type { SysUser } from '@/types/api/system/user'

interface SysRoleWithFlag extends SysRole {
  /** 用户是否已拥有此角色 */
  flag?: boolean
}

const proxy = getCurrentInstance()!.proxy!
const emit = defineEmits<{ success: [] }>()

const visible = ref<boolean>(false)
const loading = ref<boolean>(false)
const submitting = ref<boolean>(false)
const total = ref<number>(0)
const pageNum = ref<number>(1)
const pageSize = ref<number>(10)
const roleIds = ref<number[]>([])
const roles = ref<SysRoleWithFlag[]>([])
const user = ref<SysUser>({})
const roleTableRef = ref<any>(null)

/** 当前页展示的角色（勾选状态由 reserve-selection 跨页保留） */
const pagedRoles = computed(() =>
  roles.value.slice((pageNum.value - 1) * pageSize.value, pageNum.value * pageSize.value)
)

/** 打开弹窗并加载该用户已拥有的角色 */
function open(userId?: number) {
  if (!userId) return
  visible.value = true
  loading.value = true
  roleIds.value = []
  pageNum.value = 1
  getAuthRole(userId).then(response => {
    user.value = response.user
    roles.value = response.roles
    total.value = roles.value.length
    nextTick(() => {
      roleTableRef.value?.clearSelection()
      roles.value.forEach((row) => {
        if (row.flag) {
          roleTableRef.value?.toggleRowSelection(row, true)
        }
      })
    })
  }).finally(() => {
    loading.value = false
  })
}

/** 单击行切换勾选（停用角色不可选） */
function clickRow(row: SysRoleWithFlag) {
  if (checkSelectable(row)) {
    roleTableRef.value?.toggleRowSelection(row)
  }
}

function getRowKey(row: SysRoleWithFlag): number {
  return row.roleId!
}

function checkSelectable(row: SysRoleWithFlag): boolean {
  return row.status === "0"
}

function handleSelectionChange(selection: SysRoleWithFlag[]) {
  roleIds.value = selection.map(item => item.roleId!)
}

/** 提交授权，成功后通知父页刷新列表 */
function submitForm() {
  submitting.value = true
  updateAuthRole({ userId: user.value.userId!, roleIds: roleIds.value.join(",") }).then(() => {
    proxy.$modal.msgSuccess("授权成功")
    visible.value = false
    emit("success")
  }).finally(() => {
    submitting.value = false
  })
}

/** 关闭动画结束后再清空，避免关闭过程中内容先消失 */
function reset() {
  roles.value = []
  roleIds.value = []
  user.value = {}
  total.value = 0
  pageNum.value = 1
  loading.value = false
  submitting.value = false
}

defineExpose({ open })
</script>
