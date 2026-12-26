<template>
   <div class="app-container">
      <el-form :model="queryParams" ref="queryRef" :inline="true" label-width="80px">
         <el-form-item label="登录地址" prop="ipaddr">
            <el-input
               v-model="queryParams.ipaddr"
               placeholder="请输入登录地址"
               clearable
               style="width: 200px"
               @keyup.enter="handleQuery"
            />
         </el-form-item>
         <el-form-item label="工号" prop="employeeId">
            <el-input
               v-model="queryParams.employeeId"
               placeholder="请输入用户工号"
               clearable
               style="width: 200px"
               @keyup.enter="handleQuery"
            />
         </el-form-item>
         <el-form-item>
            <el-button type="primary" icon="Search" @click="handleQuery">搜索</el-button>
            <el-button icon="Refresh" @click="resetQuery">重置</el-button>
         </el-form-item>
      </el-form>
      <el-table
         ref="tableRef"
         v-loading="loading"
         :data="onlineList.slice((pageNum - 1) * pageSize, pageNum * pageSize)"
         style="width: 100%;"
         @sort-change="handleSortChange"
      >
        <template #empty>
          <MousseEmpty description="暂无数据" />
        </template>
         <el-table-column label="序号" width="50" type="index" align="center">
            <template #default="scope">
               <span>{{ (pageNum - 1) * pageSize + scope.$index + 1 }}</span>
            </template>
         </el-table-column>
         <el-table-column label="会话编号" align="center" prop="tokenId" :show-overflow-tooltip="true" />
         <el-table-column label="登录人员" align="center" prop="displayName" :show-overflow-tooltip="true" min-width="150" sortable="custom">
            <template #default="scope">
               <span>{{ scope.row.displayName || formatPersonName(scope.row.nickName, scope.row.employeeId, scope.row.employeeId || '—') }}</span>
            </template>
         </el-table-column>
         <el-table-column label="所属部门" align="center" prop="deptName" :show-overflow-tooltip="true" />
         <el-table-column label="主机" align="center" prop="ipaddr" :show-overflow-tooltip="true" />
         <el-table-column label="登录地点" align="center" prop="loginLocation" :show-overflow-tooltip="true" />
         <el-table-column label="操作系统" align="center" prop="os" :show-overflow-tooltip="true" />
         <el-table-column label="浏览器" align="center" prop="browser" :show-overflow-tooltip="true" />
         <el-table-column label="登录时间" align="center" prop="loginTime" width="180" sortable="custom">
            <template #default="scope">
               <span>{{ parseTime(scope.row.loginTime) }}</span>
            </template>
         </el-table-column>
         <el-table-column label="操作" width="90" fixed="right" align="center" class-name="small-padding fixed-width">
            <template #default="scope">
               <el-button class="ms-operation-btn" size="small" link type="danger" icon="Delete" @click="handleForceLogout(scope.row)" v-hasPermi="['monitor:online:forceLogout']">强退</el-button>
            </template>
         </el-table-column>
      </el-table>

      <pagination v-show="total > 0" :total="total" v-model:page="pageNum" v-model:limit="pageSize" />
   </div>
</template>

<script setup lang="ts" name="Online">
import { forceLogout, list as initData } from "@/api/monitor/online"
import type { SysUserOnline, OnlineQueryParams } from '@/types/api/monitor/online'
import { formatPersonName } from '@/utils/person'
import { useMousseTableSort } from '@/utils/tableSort'

const proxy = getCurrentInstance()!.proxy!

const onlineList = ref<SysUserOnline[]>([])
const loading = ref<boolean>(true)
const total = ref<number>(0)
const pageNum = ref<number>(1)
const pageSize = ref<number>(10)

const queryParams = ref<OnlineQueryParams>({
  ipaddr: undefined,
  employeeId: undefined,
  orderByColumn: undefined,
  isAsc: undefined
})
const { tableRef, handleSortChange, resetSort } = useMousseTableSort(queryParams, () => getList())

/** 查询登录日志列表 */
function getList() {
  loading.value = true
  initData(queryParams.value).then(response => {
    onlineList.value = response.rows
    total.value = response.total
    loading.value = false
  })
}

/** 搜索按钮操作 */
function handleQuery() {
  pageNum.value = 1
  getList()
}

/** 重置按钮操作 */
function resetQuery() {
  proxy.resetForm("queryRef")
  resetSort()
  handleQuery()
}

/** 强退按钮操作 */
function handleForceLogout(row: SysUserOnline) {
  proxy.$modal.confirm('是否确认强退名称为"' + (row.displayName || formatPersonName(row.nickName, row.employeeId, row.employeeId || '—')) + '"的用户?').then(function () {
    return forceLogout(row.tokenId!)
  }).then(() => {
    getList()
    proxy.$modal.msgSuccess("删除成功")
  }).catch(() => {})
}

getList()
</script>
