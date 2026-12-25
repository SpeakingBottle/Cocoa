package com.ruoyi.demo.service;

import java.util.Collection;
import com.ruoyi.demo.domain.DemoTicket;

/**
 * 示例工单纯策略：数据范围、编辑、取消、完成条件均为无状态函数，便于单独验证。
 * 角色只决定数据范围；动作是否可用还由方法权限标识、当前状态和归属共同决定。
 */
public final class DemoTicketPolicy
{
    public static final String STATUS_PENDING = "pending";
    public static final String STATUS_PROCESSING = "processing";
    public static final String STATUS_COMPLETED = "completed";
    public static final String STATUS_REJECTED = "rejected";
    public static final String STATUS_CANCELLED = "cancelled";

    public static final String ROLE_ADMIN = "admin";
    public static final String ROLE_MANAGER = "demo_manager";
    public static final String ROLE_HANDLER = "demo_handler";
    public static final String ROLE_REQUESTER = "demo_requester";

    private DemoTicketPolicy()
    {
    }

    /**
     * 角色范围优先级：admin（超管或 admin 角色） > demo_manager > demo_handler > demo_requester。
     * 没有匹配角色时返回 NONE，由 SQL 保证不返回任何行。
     */
    public static DemoTicketScope resolveScope(Collection<String> roleKeys, boolean superAdmin)
    {
        if (superAdmin || contains(roleKeys, ROLE_ADMIN))
        {
            return DemoTicketScope.ALL;
        }
        if (contains(roleKeys, ROLE_MANAGER))
        {
            return DemoTicketScope.ALL;
        }
        if (contains(roleKeys, ROLE_HANDLER))
        {
            return DemoTicketScope.HANDLER;
        }
        if (contains(roleKeys, ROLE_REQUESTER))
        {
            return DemoTicketScope.REQUESTER;
        }
        return DemoTicketScope.NONE;
    }

    /**
     * 当前用户是否可查看该工单（列表的 SQL 范围条件与此口径一致）。
     */
    public static boolean canView(DemoTicketScope scope, DemoTicket ticket, Long userId)
    {
        if (ticket == null || scope == null || scope == DemoTicketScope.NONE)
        {
            return false;
        }
        if (scope == DemoTicketScope.ALL)
        {
            return true;
        }
        if (userId == null)
        {
            return false;
        }
        if (scope == DemoTicketScope.HANDLER)
        {
            return STATUS_PENDING.equals(ticket.getStatus()) || userId.equals(ticket.getHandlerId());
        }
        return scope == DemoTicketScope.REQUESTER && userId.equals(ticket.getApplicantId());
    }

    /**
     * 编辑严格限申请人本人且状态为待受理；管理员身份不放宽归属。
     */
    public static boolean canEdit(DemoTicket ticket, Long userId)
    {
        return ticket != null && userId != null
                && STATUS_PENDING.equals(ticket.getStatus())
                && userId.equals(ticket.getApplicantId());
    }

    /**
     * 取消：待受理阶段由申请人本人或管理员执行。
     */
    public static boolean canCancel(DemoTicket ticket, Long userId, boolean isAdmin)
    {
        return ticket != null && STATUS_PENDING.equals(ticket.getStatus())
                && (isAdmin || (userId != null && userId.equals(ticket.getApplicantId())));
    }

    /**
     * 完成：处理中工单仅受理人本人可执行；管理员可代办。
     */
    public static boolean canComplete(DemoTicket ticket, Long userId, boolean isAdmin)
    {
        return ticket != null && STATUS_PROCESSING.equals(ticket.getStatus())
                && (isAdmin || (userId != null && userId.equals(ticket.getHandlerId())));
    }

    private static boolean contains(Collection<String> roleKeys, String expected)
    {
        return roleKeys != null && roleKeys.contains(expected);
    }
}
