/** 示例工单类型、请求与响应定义（字段与后端 com.ruoyi.demo 一一对应，标识统一按字符串处理）。 */
import type { PageDomain } from '../common'

export type DemoTicketActionKey = 'cancel' | 'accept' | 'reject' | 'complete'

export interface DemoTicketQuery extends PageDomain {
  pageNum?: number
  pageSize?: number
  ticketNo?: string
  title?: string
  ticketType?: string
  priority?: string
  status?: string
  /** yyyy-MM-dd，含当天 */
  beginDate?: string
  /** yyyy-MM-dd，含当天 */
  endDate?: string
}

export interface DemoTicketVo {
  ticketId: string
  ticketNo: string
  title: string
  ticketType: string
  priority: string
  status: string
  applicantId: string
  applicantName?: string | null
  handlerId?: string | null
  handlerName?: string | null
  expectedDate?: string | null
  /** 列表不返回，仅详情包含全文 */
  description?: string | null
  createBy?: string
  createTime?: string
  updateBy?: string
  /** 最近更新人展示名（后端派生：昵称+工号） */
  updateByName?: string
  updateTime?: string | null
}

export interface DemoTicketLogVo {
  logId: string
  action: string
  fromStatus?: string | null
  toStatus: string
  operatorId: string
  operatorName?: string | null
  remark?: string | null
  createTime: string
}

export interface DemoTicketDetailVo {
  ticket: DemoTicketVo
  logs: DemoTicketLogVo[]
}

export interface DemoTicketCreateRequest {
  title: string
  ticketType: string
  priority: string
  expectedDate?: string | null
  description: string
}

export interface DemoTicketUpdateRequest {
  title: string
  priority: string
  expectedDate?: string | null
  description: string
}

export interface DemoTicketActionRequest {
  remark?: string | null
}

export interface DemoTicketCreateVo {
  ticketId: string
  ticketNo: string
}
