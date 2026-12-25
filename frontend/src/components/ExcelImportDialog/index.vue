<template>
  <el-dialog :title="title" v-model="visible" :width="width" append-to-body @closed="handleClose">
    <el-upload ref="uploadRef" :limit="1" accept=".xlsx, .xls" :headers="headers" :action="uploadUrl" :disabled="isUploading" :on-progress="handleProgress" :on-change="handleFileChange" :on-remove="handleFileRemove" :on-success="handleSuccess" :auto-upload="false" drag>
      <el-icon class="el-icon--upload"><upload-filled /></el-icon>
      <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
      <template #tip>
        <div class="el-upload__tip text-center">
          <div v-if="description" class="el-upload__tip">{{ description }}</div>
          <div v-if="showUpdateSupport" class="el-upload__tip">
            <el-checkbox v-model="updateSupport"> {{ updateSupportLabel }} </el-checkbox>
          </div>
          <span>仅允许导入xls、xlsx格式文件。</span>
          <el-link v-if="templateUrl" type="primary" underline="never" style="font-size: 12px; vertical-align: baseline" @click="handleDownloadTemplate">{{ templateLabel }}</el-link>
        </div>
      </template>
    </el-upload>
    <template #footer>
      <div class="dialog-footer">
        <el-button type="primary" @click="handleSubmit">确 定</el-button>
        <el-button @click="visible = false">取 消</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import type {  AjaxResult } from '@/types/api/common'
import { getToken } from '@/utils/auth'

const proxy = getCurrentInstance()!.proxy!

const props = defineProps({
  // 对话框标题
  title: {
    type: String,
    default: '数据导入'
  },
  // 对话框宽度
  width: {
    type: String,
    default: '400px'
  },
  // 上传接口地址（必传）
  action: {
    type: String,
    required: true
  },
  // 模板下载接口地址，不传则不显示下载模板链接
  templateAction: {
    type: String,
    default: ''
  },
  // 模板文件名前缀
  templateFileName: {
    type: String,
    default: 'template'
  },
  // 模板下载链接文案，兼容通用导入页面的默认文案。
  templateLabel: {
    type: String,
    default: '下载模板'
  },
  // 是否展示覆盖已有数据的选项；只允许追加的导入场景应关闭该选项。
  showUpdateSupport: {
    type: Boolean,
    default: true
  },
  // 结果串读哪个字段：false=读 msg（`ExcelUtil` 导入的惯例）、true=读 data。
  // 结果串放在 data 的接口（如节假日导入的「导入 N 条 / 跳过 M 条」——后端刻意用
  // `success((Object) …)` 避开 `success(String msg)` 重载）必须开这个，否则只弹「操作成功」。
  resultFromData: {
    type: Boolean,
    default: false
  },
  // 导入场景说明：展示当前导入用途与服务端校验规则。
  description: {
    type: String,
    default: ''
  },
  // 覆盖更新勾选框的说明文字
  updateSupportLabel: {
    type: String,
    default: '是否更新已经存在的数据'
  }
})

const emit = defineEmits(['success'])

const uploadRef = ref<any>()
const visible = ref<boolean>(false)
const selectedFile = ref<any>(null)
const isUploading = ref<boolean>(false)
const updateSupport = ref<boolean>(false)
const headers = { Authorization: 'Bearer ' + getToken() }

const uploadUrl = computed(() => {
  return import.meta.env.VITE_APP_BASE_API + props.action + '?updateSupport=' + (updateSupport.value ? 1 : 0)
})

const templateUrl = computed(() => !!props.templateAction)

// 打开对话框（供父组件通过 ref 调用）
function open(): void {
  updateSupport.value = false
  isUploading.value = false
  visible.value = true
  nextTick(() => {
    selectedFile.value = null
    uploadRef.value?.clearFiles()
  })
}

// 关闭时清理
function handleClose(): void {
  isUploading.value = false
  selectedFile.value = null
  uploadRef.value?.clearFiles()
}

// 下载模板
function handleDownloadTemplate(): void {
  proxy.download(props.templateAction, {}, `${props.templateFileName}_${new Date().getTime()}.xlsx`)
}

// 上传进度
function handleProgress(): void {
  isUploading.value = true
}

/** 文件选择处理 */
const handleFileChange = (file: any): void => {
  selectedFile.value = file
}

/** 文件删除处理 */
const handleFileRemove = (file: any) => {
  selectedFile.value = null
}

// 上传成功
function handleSuccess(response: AjaxResult) {
  visible.value = false
  isUploading.value = false
  selectedFile.value = null
  uploadRef.value?.clearFiles()
  // 结果串字段由调用方指定（见 resultFromData prop 注释）；data 缺失时回退 msg，
  // 免得开了开关却拿到空提示
  const resultText = props.resultFromData ? response.data || response.msg : response.msg
  proxy.$alert("<div style='overflow:auto;overflow-x:hidden;max-height:70vh;padding:10px 20px 0;'>" + resultText + '</div>', '导入结果', { dangerouslyUseHTMLString: true })
  emit('success')
}

// 提交上传
function handleSubmit() {
  const file = selectedFile.value
  if (!file || file.length === 0 || !file.name.toLowerCase().endsWith('.xls') && !file.name.toLowerCase().endsWith('.xlsx')) {
    proxy.$modal.msgError("请选择后缀为 “xls”或“xlsx”的文件。")
    return
  }
  uploadRef.value.submit()
}

defineExpose({ open })
</script>
