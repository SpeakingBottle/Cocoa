import Cookies from 'js-cookie'

const TokenKey = 'Admin-Token'

/** 读取本地登录凭证（仅工号密码登录）。 */
export function getToken(): string | undefined {
  return Cookies.get(TokenKey)
}

export function setToken(token: string): string | undefined {
  return Cookies.set(TokenKey, token)
}

export function removeToken(): void {
  Cookies.remove(TokenKey)
}
