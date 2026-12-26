package com.ruoyi.common.utils;

import java.util.Map;

import com.github.pagehelper.Page;
import com.github.pagehelper.PageHelper;
import com.ruoyi.common.core.page.PageDomain;
import com.ruoyi.common.core.page.TableSupport;

/**
 * 列表排序统一入口：把 el-table 的 orderByColumn 映射为白名单内的安全 ORDER BY。
 *
 * <p>系统设计规则：表格的时间列、人员列必须支持排序；人员列按姓名拼音排序。
 * 新功能列表在 Controller 调用 {@link #startPage(Map)}，映射键与前端列 prop 完全一致，
 * 值只能是代码常量表达式（联表字段须带别名）。人员展示列使用 {@link #pinyin(String)}。</p>
 *
 * <p>为什么不直接使用默认 startPage：默认实现把任意请求列名转下划线后拼入 SQL，
 * 既无法限制开放列，也无法为人员列指定中文拼音排序规则。本工具只接受白名单键，
 * 未命中时保持 SQL 默认顺序，不抛错、不透传用户输入；方向只归一为 asc / desc。</p>
 */
public final class MousseSortUtils
{
    /** MySQL 8 中文拼音排序规则：按汉字拼音（含首字母顺序）排列。 */
    public static final String PINYIN_COLLATION = "utf8mb4_zh_0900_as_cs";

    private MousseSortUtils()
    {
    }

    /**
     * 按白名单启动分页并追加安全排序。
     *
     * @param whitelist 前端列 prop → SQL 排序表达式（必须全部是代码常量）
     */
    public static void startPage(Map<String, String> whitelist)
    {
        PageDomain pageDomain = TableSupport.buildPageRequest();
        String orderBy = resolveOrderBy(whitelist, pageDomain.getOrderByColumn(), pageDomain.getIsAsc());
        Page<?> page = PageHelper.startPage(pageDomain.getPageNum(), pageDomain.getPageSize());
        page.setReasonable(pageDomain.getReasonable());
        if (orderBy != null)
        {
            // 表达式来自代码常量且方向已归一；PageHelper 的 setOrderBy 会拒绝 COLLATE 等合法语法。
            page.setUnsafeOrderBy(orderBy);
        }
    }

    /**
     * 生成安全排序片段；白名单外返回 null（调用方保持默认排序）。
     *
     * @param whitelist 白名单
     * @param column    前端排序列 prop
     * @param direction 前端排序方向，仅 desc/descending 视为降序，其余按升序
     * @return 形如 {@code t.create_time desc} 的常量映射结果
     */
    public static String resolveOrderBy(Map<String, String> whitelist, String column, String direction)
    {
        if (whitelist == null || column == null || column.isEmpty())
        {
            return null;
        }
        String expression = whitelist.get(column);
        if (expression == null || expression.trim().isEmpty())
        {
            return null;
        }
        boolean desc = "desc".equalsIgnoreCase(direction) || "descending".equalsIgnoreCase(direction);
        return expression + (desc ? " desc" : " asc");
    }

    /**
     * 人员姓名/展示名按中文拼音排序的表达式；入参必须是代码常量或受信任的 SQL 片段。
     */
    public static String pinyin(String expression)
    {
        return expression + " collate " + PINYIN_COLLATION;
    }
}
