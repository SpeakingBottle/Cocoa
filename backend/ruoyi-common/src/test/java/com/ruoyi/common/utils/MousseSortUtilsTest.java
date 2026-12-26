package com.ruoyi.common.utils;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.util.Map;
import org.junit.jupiter.api.Test;

class MousseSortUtilsTest
{
    private static final Map<String, String> WHITELIST = Map.of(
            "createTime", "t.create_time",
            "personName", MousseSortUtils.pinyin("concat(t.nick_name, t.employee_id)"));

    @Test
    void resolvesWhitelistedColumnsInBothDirections()
    {
        assertEquals("t.create_time asc", MousseSortUtils.resolveOrderBy(WHITELIST, "createTime", "ascending"));
        assertEquals("t.create_time desc", MousseSortUtils.resolveOrderBy(WHITELIST, "createTime", "descending"));
        assertEquals("t.create_time asc", MousseSortUtils.resolveOrderBy(WHITELIST, "createTime", null));
    }

    @Test
    void personColumnUsesPinyinCollation()
    {
        assertEquals("concat(t.nick_name, t.employee_id) collate utf8mb4_zh_0900_as_cs desc",
                MousseSortUtils.resolveOrderBy(WHITELIST, "personName", "desc"));
    }

    @Test
    void unknownColumnOrInjectedDirectionCannotReachSql()
    {
        assertNull(MousseSortUtils.resolveOrderBy(WHITELIST, "t.create_time; drop table sys_user", "desc"));
        assertEquals("t.create_time asc", MousseSortUtils.resolveOrderBy(WHITELIST, "createTime", "desc; drop table sys_user"));
        assertNull(MousseSortUtils.resolveOrderBy(null, "createTime", "desc"));
        assertNull(MousseSortUtils.resolveOrderBy(WHITELIST, null, "desc"));
    }
}
