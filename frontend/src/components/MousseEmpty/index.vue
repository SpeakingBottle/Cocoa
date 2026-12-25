<template>
  <!-- 慕斯空态：一只线条勾勒的空甜品杯，杯内两道虚线弧表示内容尚未到来。 -->
  <el-empty class="ms-empty" :description="description" :image-size="140">
    <template #image>
      <svg class="ms-empty-art" viewBox="0 0 140 108" fill="none" aria-hidden="true">
        <!-- 杯底落影 -->
        <ellipse cx="70" cy="99" rx="31" ry="4.5" fill="var(--el-fill-color-light)" />
        <!-- 杯碗外壁：留白为主，仅铺极浅的底色 -->
        <path
          d="M34 30 C36 49 48 65 70 67 C92 65 104 49 106 30"
          fill="var(--el-fill-color-lighter)"
          stroke="currentColor"
          stroke-opacity="0.68"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <!-- 杯口椭圆 -->
        <ellipse
          cx="70"
          cy="30"
          rx="36"
          ry="9"
          fill="var(--el-fill-color-lighter)"
          stroke="currentColor"
          stroke-opacity="0.72"
          stroke-width="2"
        />
        <!-- 杯碗内两道虚线弧：本该有内容的位置 -->
        <path
          d="M48 41 Q70 50 92 41"
          stroke="currentColor"
          stroke-opacity="0.46"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-dasharray="3 5"
        />
        <path
          d="M55 50 Q70 56 85 50"
          stroke="currentColor"
          stroke-opacity="0.34"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-dasharray="3 5"
        />
        <!-- 杯梗与杯脚 -->
        <path
          d="M70 67 V83 M53 86 Q70 80 87 86"
          stroke="currentColor"
          stroke-opacity="0.68"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <!-- 右上与左侧的两颗小糖点，保持画面呼吸 -->
        <circle cx="112" cy="20" r="2.2" fill="currentColor" fill-opacity="0.28" />
        <circle cx="27" cy="48" r="1.6" fill="currentColor" fill-opacity="0.22" />
      </svg>
    </template>
  </el-empty>
</template>

<script setup lang="ts">
/** 空态只开放说明文案；插画形状、尺寸与配色由全站统一维护。 */
defineProps({
  description: {
    type: String,
    default: '暂无数据'
  }
})
</script>

<style scoped>
.ms-empty-art {
  width: 100%;
  height: auto;
  color: var(--el-text-color-regular);
}

.ms-empty {
  padding: 32px 0 20px;
}
</style>
