package com.ruoyi.common.utils;

import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * 默认工号格式：B0001、B0002……依次递增，至少四位数字，超过 9999 后自然扩展为五位。
 *
 * <p>仅负责格式与解析；号段由数据库序列表在新增用户事务内分配，避免并发请求拿到相同工号。</p>
 */
public final class EmployeeIdUtils
{
    public static final String PREFIX = "B";
    public static final int MIN_DIGITS = 4;
    private static final Pattern DEFAULT_FORMAT = Pattern.compile("^B([0-9]{4,})$");

    private EmployeeIdUtils()
    {
    }

    public static String format(long sequence)
    {
        if (sequence <= 0)
        {
            throw new IllegalArgumentException("工号序号必须为正整数");
        }
        return PREFIX + String.format(Locale.ROOT, "%0" + MIN_DIGITS + "d", sequence);
    }

    /**
     * 解析默认格式工号对应的序号；非默认格式或超出范围返回 null，表示手工指定工号不推进号段。
     */
    public static Long parseSequence(String employeeId)
    {
        if (employeeId == null)
        {
            return null;
        }
        Matcher matcher = DEFAULT_FORMAT.matcher(employeeId);
        if (!matcher.matches())
        {
            return null;
        }
        try
        {
            long value = Long.parseLong(matcher.group(1));
            return value > 0 ? value : null;
        }
        catch (NumberFormatException ignored)
        {
            return null;
        }
    }
}
