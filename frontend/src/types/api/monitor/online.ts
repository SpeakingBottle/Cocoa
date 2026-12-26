import type { PageDomain } from '../common'

/** 在线用户分页查询参数（排序由后端在内存白名单中处理） */
export interface OnlineQueryParams extends PageDomain {
  /** 登录地址 */
  ipaddr?: string;
  /** 工号 */
  employeeId?: string;
}

/** 在线用户信息 */
export interface SysUserOnline {
  /** 会话编号 */
  tokenId?: string;
  /** 部门名称 */
  deptName?: string;
  /** 工号 */
  employeeId?: string;
  /** 昵称 */
  nickName?: string;
  /** 展示名：昵称+工号 */
  displayName?: string;
  /** 登录IP */
  ipaddr?: string;
  /** 登录地址 */
  loginLocation?: string;
  /** 浏览器类型 */
  browser?: string;
  /** 操作系统 */
  os?: string;
  /** 登录时间 */
  loginTime?: number;
}
