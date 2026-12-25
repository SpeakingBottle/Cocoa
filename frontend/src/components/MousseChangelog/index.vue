<template>
  <!--
    系统更新日志：侧栏底部的版本号按钮打开全部历史（移动端在「我的」页底部）。
    ⚠️ 内容来自 `config/releaseNotes.ts`，不读 CHANGELOG.md：后者是工程过程记录，
       含表名、接口与部署细节，不适合直接给使用者看。
    ⚠️ 版本号不带 v 存储，展示时统一加 v；当前版本取 settings.ts，不写死在数据里。
  -->
  <el-dialog
    v-model="visible"
    width="min(680px, 92vw)"
    top="6vh"
    append-to-body
    :close-on-click-modal="true"
  >
    <!-- ⚠️ 用自定义 #header 时必须把 Element 给的 `titleId` 绑到标题元素上：
         弹窗根节点靠 `aria-labelledby="titleId"` 取名，不绑就是一个指向不存在 id 的
         空引用——读屏只会念「对话」 -->
    <template #header="{ titleId }">
      <div class="ms-changelog__head">
        <div>
          <div :id="titleId" class="ms-changelog__title">系统更新日志</div>
          <div class="ms-changelog__sub">当前版本 v{{ currentVersion }}</div>
        </div>
      </div>
    </template>

    <div class="ms-changelog">
      <article
        v-for="note in entries"
        :key="note.version"
        class="ms-changelog__item"
        :class="{ 'is-current': note.version === currentVersion }"
      >
        <button
          type="button"
          class="ms-changelog__row"
          :disabled="!note.groups?.length"
          :aria-expanded="note.groups?.length ? isExpanded(note.version) : undefined"
          @click="toggle(note.version)"
        >
          <span class="ms-changelog__ver">v{{ note.version }}</span>
          <span class="ms-changelog__date">{{ note.date }}</span>
          <span v-if="note.version === currentVersion" class="ms-changelog__badge">当前版本</span>
          <el-icon v-if="note.groups?.length" class="ms-changelog__chevron" :class="{ 'is-open': isExpanded(note.version) }">
            <ArrowDown />
          </el-icon>
        </button>

        <p class="ms-changelog__summary">{{ note.summary }}</p>

        <div v-show="note.groups?.length && isExpanded(note.version)" class="ms-changelog__groups">
          <section v-for="group in note.groups" :key="group.title" class="ms-changelog__group">
            <h4 class="ms-changelog__group-title">{{ group.title }}</h4>
            <ul class="ms-changelog__list">
              <li v-for="item in group.items" :key="item">{{ item }}</li>
            </ul>
          </section>
        </div>
      </article>
    </div>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import defaultSettings from '@/settings'
import { releaseNotes, type ReleaseNote } from '@/config/releaseNotes'

defineOptions({ name: 'MousseChangelog' })

const props = defineProps({
  modelValue: { type: Boolean, default: false }
})
const emit = defineEmits<{ (e: 'update:modelValue', value: boolean): void }>()

const currentVersion = defaultSettings.version.replace(/^v/i, '')

const visible = computed({
  get: () => props.modelValue,
  set: (value: boolean) => emit('update:modelValue', value)
})

const entries = computed<ReleaseNote[]>(() => releaseNotes)

/** 展开的版本：当前版本默认展开，其余默认收起 */
const expanded = ref<Set<string>>(new Set())

watch(
  () => props.modelValue,
  (open) => {
    if (!open) return
    const seed = new Set<string>()
    const current = entries.value.find((n) => n.version === currentVersion)
    if (current?.groups?.length) seed.add(current.version)
    expanded.value = seed
  },
  { immediate: true }
)

function isExpanded(version: string): boolean {
  return expanded.value.has(version)
}

function toggle(version: string): void {
  const note = entries.value.find((n) => n.version === version)
  if (!note?.groups?.length) return
  const next = new Set(expanded.value)
  if (next.has(version)) next.delete(version)
  else next.add(version)
  expanded.value = next
}
</script>

<style lang="scss" scoped>
.ms-changelog__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.ms-changelog__title {
  font-size: 17px;
  font-weight: 600;
  line-height: 24px;
  color: var(--el-text-color-primary);
}

.ms-changelog__sub {
  margin-top: 2px;
  font-size: 12px;
  line-height: 18px;
  color: var(--el-text-color-secondary);
}

.ms-changelog {
  max-height: calc(100vh - 220px);
  overflow-y: auto;
  padding-right: 4px;
}

.ms-changelog__item {
  padding: 14px 14px 10px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: var(--ms-radius-md);

  & + & {
    margin-top: 10px;
  }

  &.is-current {
    border-color: var(--el-color-primary-light-7);
    background: var(--el-color-primary-light-9);
  }
}

.ms-changelog__row {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  text-align: left;
  cursor: pointer;
  color: inherit;

  &:disabled {
    cursor: default;
  }
}

.ms-changelog__ver {
  font-size: 15px;
  font-weight: 600;
  line-height: 22px;
  color: var(--el-text-color-primary);
  font-variant-numeric: tabular-nums;
}

.ms-changelog__date {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  font-variant-numeric: tabular-nums;
}

.ms-changelog__badge {
  padding: 0 6px;
  font-size: 11px;
  line-height: 18px;
  color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
  border: 1px solid var(--el-color-primary-light-7);
  border-radius: var(--ms-radius-pill);
}

.ms-changelog__chevron {
  margin-left: auto;
  color: var(--el-text-color-secondary);
  transition: transform 0.18s ease;

  &.is-open {
    transform: rotate(180deg);
  }
}

.ms-changelog__summary {
  margin: 8px 0 0;
  font-size: 13px;
  line-height: 21px;
  color: var(--el-text-color-regular);
}

.ms-changelog__groups {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed var(--el-border-color-lighter);
}

.ms-changelog__group + .ms-changelog__group {
  margin-top: 10px;
}

.ms-changelog__group-title {
  margin: 0 0 4px;
  font-size: 12px;
  font-weight: 600;
  line-height: 20px;
  color: var(--el-text-color-secondary);
}

.ms-changelog__list {
  margin: 0;
  padding-left: 18px;

  li {
    font-size: 13px;
    line-height: 22px;
    color: var(--el-text-color-regular);
  }
}

@media (max-width: 640px) {
  .ms-changelog {
    max-height: calc(100vh - 180px);
  }

  .ms-changelog__item {
    padding: 12px 12px 8px;
  }
}
</style>
