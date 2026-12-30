package com.ruoyi.common.utils;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class PersonNameUtilsTest
{
    @Test
    void joinsNicknameAndWorkNoWithoutSeparator()
    {
        assertEquals("慕斯B0001", PersonNameUtils.display("慕斯", "B0001"));
        assertEquals("陈博文B0100", PersonNameUtils.display("陈博文", "B0100"));
    }

    @Test
    void fallsBackToTheOnlyAvailablePart()
    {
        assertEquals("B0001", PersonNameUtils.display(null, "B0001"));
        assertEquals("B0001", PersonNameUtils.display("  ", " B0001 "));
        assertEquals("慕斯", PersonNameUtils.display(" 慕斯 ", ""));
        assertEquals("慕斯", PersonNameUtils.display("慕斯", null));
    }

    @Test
    void avoidsDuplicateOrDirtyOutput()
    {
        assertEquals("B0001", PersonNameUtils.display("B0001", "B0001"));
        assertEquals("B0001", PersonNameUtils.display(" B0001 ", "B0001"));
        assertEquals("", PersonNameUtils.display(null, null));
        assertEquals("", PersonNameUtils.display(" ", " "));
        assertEquals("陈博文review_tmp", PersonNameUtils.display(" 陈博文 ", " review_tmp "));
    }
}
