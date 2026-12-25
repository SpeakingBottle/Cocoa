import request from '@/utils/request'
import type {
  AjaxResult,
  TableDataInfo,
  DemoTicketActionRequest,
  DemoTicketCreateRequest,
  DemoTicketCreateVo,
  DemoTicketDetailVo,
  DemoTicketQuery,
  DemoTicketUpdateRequest,
  DemoTicketVo
} from '@/types'

/** 工单列表与筛选（数据范围由后端按角色过滤后再分页）。 */
export function listTicket(query: DemoTicketQuery): Promise<TableDataInfo<DemoTicketVo>> {
  return request({ url: '/demo/ticket/list', method: 'get', params: query })
}

/** 工单详情与按 log_id 升序的流转记录。 */
export function getTicket(ticketId: string): Promise<AjaxResult<DemoTicketDetailVo>> {
  return request({ url: '/demo/ticket/' + encodeURIComponent(ticketId), method: 'get' })
}

/** 提交新工单，返回主键与业务编号。 */
export function createTicket(data: DemoTicketCreateRequest): Promise<AjaxResult<DemoTicketCreateVo>> {
  return request({ url: '/demo/ticket', method: 'post', data })
}

/** 编辑本人待受理工单（不传 ticketType）。 */
export function updateTicket(ticketId: string, data: DemoTicketUpdateRequest): Promise<AjaxResult> {
  return request({ url: '/demo/ticket/' + encodeURIComponent(ticketId), method: 'put', data })
}

/** 取消待受理工单，remark 选填。 */
export function cancelTicket(ticketId: string, data: DemoTicketActionRequest = {}): Promise<AjaxResult> {
  return request({ url: '/demo/ticket/' + encodeURIComponent(ticketId) + '/cancel', method: 'post', data })
}

/** 受理待受理工单，无请求体。 */
export function acceptTicket(ticketId: string): Promise<AjaxResult> {
  return request({ url: '/demo/ticket/' + encodeURIComponent(ticketId) + '/accept', method: 'post' })
}

/** 驳回待受理工单，remark 必填。 */
export function rejectTicket(ticketId: string, data: DemoTicketActionRequest): Promise<AjaxResult> {
  return request({ url: '/demo/ticket/' + encodeURIComponent(ticketId) + '/reject', method: 'post', data })
}

/** 完成处理中的工单，remark 选填。 */
export function completeTicket(ticketId: string, data: DemoTicketActionRequest = {}): Promise<AjaxResult> {
  return request({ url: '/demo/ticket/' + encodeURIComponent(ticketId) + '/complete', method: 'post', data })
}
