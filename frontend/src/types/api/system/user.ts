import type { SysRole } from './role'
import type { SysDept } from './dept'
import type { SysPost } from './post'
import type { PageDomain, AjaxResult, BaseEntity } from "../common";

/** 用户分页查询参数 */
export interface UserQueryParams extends PageDomain {
  /** 工号或昵称关键词 */
  employeeId?: string;
  /** 手机号码 */
  phonenumber?: string;
  /** 状态（0正常 1停用） */
  status?: '0' | '1';
  /** 部门编号 */
  deptId?: number;
  /** 创建时间与附加筛选 */
  params?: {
    beginTime?: string;
    endTime?: string;
    /** 角色筛选：逗号分隔的 role_key（用户管理页按所选角色过滤） */
    roleKeys?: string;
  };
}

/** 角色授权用户分页查询参数 */
export interface AuthUserQueryParams extends UserQueryParams {
  /** 角色编号 */
  roleId?: number;
}

/** 用户信息 */
export interface SysUser extends BaseEntity {
  /** 用户ID */
  userId?: number;
  /** 部门ID */
  deptId?: number;
  /** 工号 */
  employeeId?: string;
  /** 昵称 */
  nickName?: string;
  /** 用户邮箱 */
  email?: string;
  /** 手机号码 */
  phonenumber?: string;
  /** 用户性别（0男 1女 2未知） */
  sex?: '0' | '1' | '2';
  /** 用户头像 */
  avatar?: string;
  /** 密码 */
  password?: string;
  /** 状态（0正常 1停用） */
  status?: '0' | '1';
  /** 部门对象 */
  dept?: SysDept;
  /** 角色对象 */
  roles?: SysRole[];
  /** 一级部门名称（列表派生字段，非库列） */
  topDeptName?: string;
  /** 已分配角色名称（列表派生字段，多个以「、」连接） */
  roleNames?: string;
  /** 创建者展示名（后端派生：昵称+工号） */
  createByName?: string;
  /** 更新者展示名（后端派生：昵称+工号） */
  updateByName?: string;
  /** 角色组 */
  roleIds?: number[];
  /** 岗位组 */
  postIds?: number[];
  /** 最后登录 IP（详情接口返回） */
  loginIp?: string;
  /** 最后登录时间（详情接口返回） */
  loginDate?: string;
}

/** 注册信息 */
export interface SysRegister {
  /** 工号 */
  employeeId?: string;
  /** 密码 */
  password?: string;
  /** 验证码 */
  code?: string;
  /** 唯一标识 */
  uuid?: string;
}

/** 用户详情查询响应 */
export interface UserFormDataResult extends AjaxResult {
  /** 用户信息 */
  data?: SysUser
  /** 用户的岗位ID列表 */
  postIds?: number[]
  /** 用户的角色ID列表 */
  roleIds?: number[]
  /** 所有角色列表 */
  roles: SysRole[]
  /** 所有岗位列表 */
  posts: SysPost[]
}

/** 用户个人资料响应 */
export interface UserProfileResult extends AjaxResult {
  /** 角色分组 */
  roleGroup: string
  /** 岗位分组 */
  postGroup: string
}

/** 用户头像上传响应 */
export interface UserProfileAvatarResult extends AjaxResult {
  /** 头像地址 */
  imgUrl: string
}

/** 用户授权角色响应 */
export interface UserAuthRoleResult extends AjaxResult {
  /** 用户信息 */
  user: SysUser
  /** 角色列表 */
  roles: SysRole[]
}
