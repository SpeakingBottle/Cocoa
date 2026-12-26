package com.ruoyi.common.utils;

/**
 * 人员展示口径：昵称 + 工号（如「慕斯mousse」）。
 *
 * <p>昵称、工号缺一项回退另一方；昵称与工号相同或都为空时不重复拼接。
 * 列表 SQL 使用等价拼接表达式，内存对象（如在线会话）与前端使用同一口径。</p>
 */
public final class PersonNameUtils
{
    private PersonNameUtils()
    {
    }

    public static String display(String nickname, String workNo)
    {
        String nick = nickname == null ? "" : nickname.trim();
        String account = workNo == null ? "" : workNo.trim();
        if (nick.isEmpty() || nick.equals(account))
        {
            return account;
        }
        if (account.isEmpty())
        {
            return nick;
        }
        return nick + account;
    }
}
