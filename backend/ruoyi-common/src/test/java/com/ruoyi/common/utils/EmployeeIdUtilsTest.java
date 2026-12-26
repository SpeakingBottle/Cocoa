package com.ruoyi.common.utils;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

class EmployeeIdUtilsTest
{
    @Test
    void formatsSequentialEmployeeIdsStartingFromB0001()
    {
        assertEquals("B0001", EmployeeIdUtils.format(1));
        assertEquals("B0002", EmployeeIdUtils.format(2));
        assertEquals("B0005", EmployeeIdUtils.format(5));
        assertEquals("B9999", EmployeeIdUtils.format(9999));
        assertEquals("B10000", EmployeeIdUtils.format(10000));
    }

    @Test
    void parsesOnlyCanonicalDefaultFormatForSequenceAdvancement()
    {
        assertEquals(1L, EmployeeIdUtils.parseSequence("B0001"));
        assertEquals(25L, EmployeeIdUtils.parseSequence("B0025"));
        assertEquals(10000L, EmployeeIdUtils.parseSequence("B10000"));
        assertNull(EmployeeIdUtils.parseSequence("b0001"));
        assertNull(EmployeeIdUtils.parseSequence("B001"));
        assertNull(EmployeeIdUtils.parseSequence("B0000"));
        assertNull(EmployeeIdUtils.parseSequence("legacy_user"));
        assertNull(EmployeeIdUtils.parseSequence(null));
    }

    @Test
    void rejectsNonPositiveSequence()
    {
        assertThrows(IllegalArgumentException.class, () -> EmployeeIdUtils.format(0));
        assertThrows(IllegalArgumentException.class, () -> EmployeeIdUtils.format(-1));
    }
}
