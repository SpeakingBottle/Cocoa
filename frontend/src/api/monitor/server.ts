import request from '@/utils/request'
import type { AjaxResult, SysServer } from '@/types'

// 获取服务信息
export function getServer(): Promise<AjaxResult<SysServer>> {
  return request({
    url: '/monitor/server',
    method: 'get'
  })
}
