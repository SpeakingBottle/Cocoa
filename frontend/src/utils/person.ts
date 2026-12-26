/**
 * 人员展示口径（前端单一入口）：昵称 + 工号，例如「陈博文admin」。
 *
 * 后端引用型人员字段（申请人、受理人、操作人员、登录人员、创建者等）已按同一口径
 * 返回昵称与工号拼接后的展示名；本地用户状态、弹窗确认等仅有 nickName / employeeId
 * 的场景统一调用本工具，缺一项回退另一方，昵称与工号相同或都为空时不重复拼接。
 */
export interface PersonNameParts {
  nickName?: string | null
  employeeId?: string | null
}

export function formatPersonName(
  nickName?: string | null,
  employeeId?: string | null,
  fallback = ''
): string {
  const nick = (nickName ?? '').trim()
  const workNo = (employeeId ?? '').trim()
  if (!nick || nick === workNo) return workNo || fallback
  if (!workNo) return nick
  return nick + workNo
}

/** 对象形态的便捷入口，常用于表格行、当前登录用户或确认弹窗。 */
export function personDisplayName(person: PersonNameParts | null | undefined, fallback = ''): string {
  return formatPersonName(person?.nickName, person?.employeeId, fallback)
}
