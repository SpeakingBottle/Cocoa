<template>
  <el-drawer title="用户信息详情" v-model="visible" direction="rtl" :size="isMobileViewport ? '100%' : '620px'"
             append-to-body :before-close="handleClose" class="detail-drawer user-detail-drawer" @closed="reset">
    <!-- 头部改成身份条：头像 + 姓名 + 状态 + 账号 / 部门。
         打开抽屉时先用列表行预填，数据回来后再补齐，避免标题区先空一下 -->
    <template #header>
      <div class="user-detail-head">
        <el-avatar :size="52" :src="avatarSrc" class="user-detail-head__avatar" @error="avatarSrc = defAva" />
        <div class="user-detail-head__main">
          <div class="user-detail-head__line">
            <span class="user-detail-head__name">{{ info.nickName || '用户详情' }}</span>
            <el-tag v-if="info.status" :type="info.status === '0' ? 'success' : 'danger'" size="small" effect="light" round>
              {{ info.status === '0' ? '正常' : '停用' }}
            </el-tag>
          </div>
          <div class="user-detail-head__meta">
            <span>{{ info.userName || '—' }}</span>
            <span class="user-detail-head__sep" aria-hidden="true">·</span>
            <span>{{ departmentText }}</span>
          </div>
        </div>
      </div>
    </template>

    <div v-loading="loading" class="user-detail-body">
      <!-- 基本信息：两列只读行 -->
      <section class="user-detail-section">
        <h4 class="user-detail-section__title">基本信息</h4>
        <div class="user-detail-grid">
          <div class="user-detail-row">
            <span class="user-detail-row__label">用户名称</span>
            <span class="user-detail-row__value">{{ text(info.nickName) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">登录账号</span>
            <span class="user-detail-row__value">{{ text(info.userName) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">部门</span>
            <span class="user-detail-row__value">{{ departmentText }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">性别</span>
            <span class="user-detail-row__value">{{ sexLabel }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">手机号码</span>
            <span class="user-detail-row__value">{{ text(info.phonenumber) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">邮箱</span>
            <span class="user-detail-row__value">{{ text(info.email) }}</span>
          </div>
          <div v-if="officeName" class="user-detail-row">
            <span class="user-detail-row__label">科室</span>
            <span class="user-detail-row__value">{{ officeName }}</span>
          </div>
        </div>
      </section>

      <!-- 角色与岗位：标签成组展示，长名单自然换行 -->
      <section class="user-detail-section">
        <h4 class="user-detail-section__title">角色与岗位</h4>
        <div class="user-detail-grid user-detail-grid--single">
          <div class="user-detail-row">
            <span class="user-detail-row__label">角色</span>
            <div class="user-detail-row__value user-detail-tags">
              <el-tag v-for="name in roleNames" :key="name" size="small" effect="light">{{ name }}</el-tag>
              <span v-if="!roleNames.length" class="user-detail-empty">未分配角色</span>
            </div>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">岗位</span>
            <div class="user-detail-row__value user-detail-tags">
              <el-tag v-for="name in postNames" :key="name" size="small" type="info" effect="light">{{ name }}</el-tag>
              <span v-if="!postNames.length" class="user-detail-empty">未分配岗位</span>
            </div>
          </div>
        </div>
      </section>

      <!-- 系统记录：审计类字段，统一用 '—' 兜住空值 -->
      <section class="user-detail-section">
        <h4 class="user-detail-section__title">系统记录</h4>
        <div class="user-detail-grid">
          <div class="user-detail-row">
            <span class="user-detail-row__label">创建者</span>
            <span class="user-detail-row__value">{{ text(info.createBy) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">创建时间</span>
            <span class="user-detail-row__value">{{ text(info.createTime) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">更新者</span>
            <span class="user-detail-row__value">{{ text(info.updateBy) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">更新时间</span>
            <span class="user-detail-row__value">{{ text(info.updateTime) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">最后登录 IP</span>
            <span class="user-detail-row__value">{{ text(info.loginIp) }}</span>
          </div>
          <div class="user-detail-row">
            <span class="user-detail-row__label">最后登录时间</span>
            <span class="user-detail-row__value">{{ text(info.loginDate) }}</span>
          </div>
          <div class="user-detail-row user-detail-row--full">
            <span class="user-detail-row__label">备注</span>
            <span class="user-detail-row__value">{{ text(info.remark) }}</span>
          </div>
        </div>
      </section>
    </div>
  </el-drawer>
</template>

<script setup lang="ts">
import defAva from '@/assets/images/profile.jpg'
import { useWindowSize } from '@vueuse/core'
import { getUser } from '@/api/system/user'
import type { SysUser } from '@/types/api/system/user'
import type { SysRole } from '@/types/api/system/role'
import type { SysPost } from '@/types/api/system/post'

const { width } = useWindowSize()
const isMobileViewport = computed(() => width.value > 0 && width.value <= 768)

const visible = ref<boolean>(false)
const loading = ref<boolean>(false)
const info = ref<SysUser>({})
const postOptions = ref<SysPost[]>([])
const roleOptions = ref<SysRole[]>([])
const avatarSrc = ref<string>(defAva)

const { sys_user_sex } = useDict("sys_user_sex")

/** 空值统一显示为「—」，避免详情里出现空白格 */
const text = (value?: string | number): string => (value === undefined || value === null || value === '') ? '—' : String(value)

const sexLabel = computed(() => selectDictLabel(sys_user_sex.value, info.value.sex) || '—')

/** 部门 = 一级部门（列表派生列 topDeptName）；详情接口不返回该列时退回直接归属部门 */
const departmentText = computed(() => info.value.topDeptName || info.value.dept?.deptName || '未归属部门')

/** 科室 = 用户直接归属部门；与部门同名（用户直接挂在一级部门）时不重复展示 */
const officeName = computed(() => {
  const deptName = info.value.dept?.deptName || ''
  return deptName && deptName !== departmentText.value ? deptName : ''
})

const roleNames = computed<string[]>(() => {
  if (!roleOptions.value.length || !info.value.roleIds?.length) return []
  return roleOptions.value
    .filter((r: SysRole) => info.value.roleIds?.includes(r.roleId))
    .map((r: SysRole) => r.roleName || '')
    .filter(Boolean)
})

const postNames = computed<string[]>(() => {
  if (!postOptions.value.length || !info.value.postIds?.length) return []
  return postOptions.value
    .filter((p: SysPost) => info.value.postIds?.includes(p.postId))
    .map((p: SysPost) => p.postName || '')
    .filter(Boolean)
})

/** 头像可能是相对上传路径，按登录用户同一口径补上接口前缀 */
const resolveAvatar = (avatar?: string): string => {
  if (!avatar) return defAva
  if (/^(https?:)?\/\//.test(avatar) || avatar.startsWith('data:')) return avatar
  return `${import.meta.env.VITE_APP_BASE_API}${avatar}`
}

/**
 * 打开详情。
 * @param userId 用户 ID
 * @param row 列表行：先预填身份信息，避免请求期间头部空白；详情接口返回后以接口数据为准
 */
const open = async (userId: number, row?: SysUser): Promise<void> => {
  info.value = row ? { ...row } : {}
  postOptions.value = []
  roleOptions.value = []
  avatarSrc.value = resolveAvatar(row?.avatar)
  visible.value = true
  loading.value = true
  try {
    const res = await getUser(userId)
    Object.assign(info.value, res.data || {})
    // 详情接口不查列表派生列，Jackson 会把 topDeptName 以 null 回传并覆盖掉列表行预填值，
    // 这里补回来，否则「部门」会退化成直接归属部门
    if (!info.value.topDeptName && row?.topDeptName) info.value.topDeptName = row.topDeptName
    postOptions.value = res.posts || []
    roleOptions.value = res.roles || []
    info.value.postIds = res.postIds || []
    info.value.roleIds = res.roleIds || []
    avatarSrc.value = resolveAvatar(info.value.avatar)
  } catch (error) {
    console.error('获取用户信息失败:', error)
  } finally {
    loading.value = false
  }
}

const handleClose = (): void => {
  visible.value = false
}

/** 等关闭动画结束再清空，避免关闭过程中内容先消失 */
const reset = (): void => {
  info.value = {}
  postOptions.value = []
  roleOptions.value = []
  avatarSrc.value = defAva
}

defineExpose({
  open
})
</script>

<style lang="scss" scoped>
/* 头部身份条：头像 + 姓名 / 状态 + 账号 · 部门 */
.user-detail-head {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.user-detail-head__avatar {
  flex: none;
  background: var(--el-fill-color-light);
  border: 1px solid var(--el-border-color-lighter);
}

.user-detail-head__main {
  min-width: 0;
}

.user-detail-head__line {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.user-detail-head__name {
  overflow: hidden;
  color: var(--el-text-color-primary);
  font-size: 16px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-detail-head__meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
  overflow: hidden;
  color: var(--el-text-color-secondary);
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-detail-head__sep {
  color: var(--el-text-color-placeholder);
}

.user-detail-body {
  min-height: 320px;
  padding: 20px 24px 28px;
}

.user-detail-section + .user-detail-section {
  margin-top: 24px;
}

/* 分区标题：主色竖条 */
.user-detail-section__title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 10px;
  color: var(--el-text-color-primary);
  font-size: 14px;
  font-weight: 600;
}

.user-detail-section__title::before {
  width: 3px;
  height: 14px;
  background: var(--el-color-primary);
  border-radius: var(--ms-radius-xs);
  content: '';
}

/* 只读行表格：发丝分隔 + 浅底标签列（与业务详情弹窗同款） */
.user-detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1px;
  background: var(--el-border-color-lighter);
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-md);
  overflow: hidden;
}

.user-detail-grid--single {
  grid-template-columns: 1fr;
}

.user-detail-row {
  display: flex;
  min-width: 0;
  background: var(--el-bg-color);
}

.user-detail-row--full {
  grid-column: 1 / -1;
}

/* 字段数为奇数时最后一项独占整行：网格底色是分隔线色，空出来的格子会露成一块灰块 */
.user-detail-grid > .user-detail-row:last-child:nth-child(odd) {
  grid-column: 1 / -1;
}

.user-detail-row__label {
  flex: 0 0 112px;
  padding: 10px 12px;
  color: var(--el-text-color-secondary);
  font-size: 13px;
  font-weight: 500;
  background: var(--el-fill-color-lighter);
}

.user-detail-row__value {
  flex: 1;
  min-width: 0;
  padding: 10px 12px;
  color: var(--el-text-color-primary);
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
}

.user-detail-tags {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

.user-detail-tags .el-tag {
  height: 22px;
}

.user-detail-empty {
  color: var(--el-text-color-placeholder);
  font-size: 13px;
}

@media (max-width: 640px) {
  .user-detail-body {
    padding: 16px;
  }

  .user-detail-grid {
    grid-template-columns: 1fr;
  }
}
</style>
