<template>
  <inner-link
    v-for="(item, index) in views"
    :key="item.path"
    :iframeId="'iframe' + index"
    v-show="route.path === item.path"
    :src="iframeUrl(item.meta.link, item.query)"
  ></inner-link>
</template>

<script setup lang="ts">
import InnerLink from "../InnerLink/index.vue"

/** 内嵌 link 路由实例：由 AppMain 按路由登记后传入（系统不使用标签页，不再依赖标签页 store） */
defineProps({
  views: {
    type: Array as PropType<any[]>,
    default: () => []
  }
})

const route = useRoute()

function iframeUrl(url: string, query: Record<string, any>): string {
  if (Object.keys(query).length > 0) {
    const params = Object.keys(query).map((key) => key + "=" + query[key]).join("&")
    return url + "?" + params
  }
  return url
}
</script>
