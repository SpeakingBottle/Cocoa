package com.ruoyi.common.utils;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class PersonNameUtilsTest
{
    @Test
    void joinsNicknameAndWorkNoWithoutSeparator()
    {
        assertEquals("慕斯admin", PersonNameUtils.display("慕斯", "admin"));
        assertEquals("陈博文admin", PersonNameUtils.display("陈博文", "admin"));
    }

    @Test
    void fallsBackToTheOnlyAvailablePart()
    {
        assertEquals("admin", PersonNameUtils.display(null, "admin"));
        assertEquals("admin", PersonNameUtils.display("  ", " admin "));
        assertEquals("慕斯", PersonNameUtils.display(" 慕斯 ", ""));
        assertEquals("慕斯", PersonNameUtils.display("慕斯", null));
    }

    @Test
    void avoidsDuplicateOrDirtyOutput()
    {
        assertEquals("admin", PersonNameUtils.display("admin", "admin"));
        assertEquals("admin", PersonNameUtils.display(" admin ", "admin"));
        assertEquals("", PersonNameUtils.display(null, null));
        assertEquals("", PersonNameUtils.display(" ", " "));
        assertEquals("陈博文review_tmp", PersonNameUtils.display(" 陈博文 ", " review_tmp "));
    }
}
