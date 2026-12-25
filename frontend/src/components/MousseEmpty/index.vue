<template>
  <!--
    慕斯空态：一叠尚未填入数据的表格卡片，替代 Element 默认灰云插画。
    与质量审核系统同类的中性插画：背卡轻微旋转、主卡带表头圆点、三行虚线表示「这里本该有数据」。
    颜色只取 --el-* 变量与 currentColor，亮 / 暗与五套皮肤自动适配。
  -->
  <el-empty class="ms-empty" :description="description" :image-size="140">
    <template #image>
      <svg class="ms-empty-art" viewBox="0 0 120 96" fill="none" aria-hidden="true">
        <!-- 落影：让卡片从页面底色上浮起，避免插画「贴」在表格卡里 -->
        <ellipse cx="60" cy="89" rx="40" ry="5" fill="var(--el-fill-color-light)" />
        <!-- 背卡：轻微旋转，读成「一叠表」而不是一张孤立的卡片 -->
        <rect
          x="36" y="6" width="66" height="70" rx="7"
          fill="var(--el-fill-color-light)"
          stroke="currentColor" stroke-opacity="0.35" stroke-width="1.5"
          transform="rotate(4 69 41)"
        />
        <!-- 主卡：卡头三颗圆点 + 分隔线，卡身三行虚线（未填写的行） -->
        <rect
          x="14" y="10" width="78" height="72" rx="8"
          fill="var(--el-fill-color-lighter)"
          stroke="currentColor" stroke-opacity="0.7" stroke-width="1.5"
        />
        <path d="M14 29h78" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.5" />
        <circle cx="24" cy="19.5" r="2.2" fill="currentColor" fill-opacity="0.6" />
        <circle cx="31.5" cy="19.5" r="2.2" fill="currentColor" fill-opacity="0.42" />
        <circle cx="39" cy="19.5" r="2.2" fill="currentColor" fill-opacity="0.24" />
        <path
          d="M25 43h26M25 55h36M25 67h22"
          stroke="currentColor" stroke-opacity="0.5" stroke-width="1.5"
          stroke-linecap="round" stroke-dasharray="2.5 4.5"
        />
      </svg>
    </template>
  </el-empty>
</template>

<script setup lang="ts">
/** 空态只开放说明文案；插画形状、尺寸与配色由全站统一维护。 */
defineProps({
  /** 空态说明：写「这里没有数据」，默认「暂无数据」 */
  description: {
    type: String,
    default: '暂无数据'
  }
})
</script>

<style scoped>
/* 插画取常规文字色：亮色浅灰、暗色中灰，五套皮肤都不用另配 */
.ms-empty-art {
  width: 100%;
  height: auto;
  color: var(--el-text-color-regular);
}

/* 表格内空态：插画与表头留出一段呼吸，底部留白略小，避免把表格卡撑得太高 */
.ms-empty {
  padding: 32px 0 20px;
}
</style>
