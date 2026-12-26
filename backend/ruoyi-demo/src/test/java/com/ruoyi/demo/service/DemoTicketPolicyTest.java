package com.ruoyi.demo.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import java.util.Arrays;
import java.util.Collections;
import org.junit.jupiter.api.Test;
import com.ruoyi.demo.domain.DemoTicket;

/**
 * 纯策略单测：角色范围优先级、可见范围及编辑/取消/完成的归属和终态规则。
 */
class DemoTicketPolicyTest
{
    private static DemoTicket ticket(String status, Long applicantId, Long handlerId)
    {
        DemoTicket ticket = new DemoTicket();
        ticket.setStatus(status);
        ticket.setApplicantId(applicantId);
        ticket.setHandlerId(handlerId);
        return ticket;
    }

    @Test
    void resolveScopeFollowsAdminManagerHandlerRequesterPriority()
    {
        assertEquals(DemoTicketScope.ALL, DemoTicketPolicy.resolveScope(null, true));
        assertEquals(DemoTicketScope.ALL, DemoTicketPolicy.resolveScope(Arrays.asList("demo_requester", "admin"), false));
        assertEquals(DemoTicketScope.ALL, DemoTicketPolicy.resolveScope(
                Arrays.asList("demo_requester", "demo_handler", "demo_manager"), false));
        assertEquals(DemoTicketScope.HANDLER, DemoTicketPolicy.resolveScope(
                Arrays.asList("demo_requester", "demo_handler"), false));
        assertEquals(DemoTicketScope.REQUESTER, DemoTicketPolicy.resolveScope(
                Arrays.asList("demo_requester"), false));
        assertEquals(DemoTicketScope.NONE, DemoTicketPolicy.resolveScope(Arrays.asList("legacy_role"), false));
        assertEquals(DemoTicketScope.NONE, DemoTicketPolicy.resolveScope(Collections.emptyList(), false));
        assertEquals(DemoTicketScope.NONE, DemoTicketPolicy.resolveScope(null, false));
    }

    @Test
    void canViewAppliesRoleDataScope()
    {
        DemoTicket pending = ticket("pending", 100L, null);
        DemoTicket processingOther = ticket("processing", 100L, 300L);
        assertTrue(DemoTicketPolicy.canView(DemoTicketScope.ALL, processingOther, 999L));
        assertTrue(DemoTicketPolicy.canView(DemoTicketScope.HANDLER, pending, 300L));
        assertFalse(DemoTicketPolicy.canView(DemoTicketScope.HANDLER, processingOther, 301L));
        assertTrue(DemoTicketPolicy.canView(DemoTicketScope.HANDLER, processingOther, 300L));
        assertTrue(DemoTicketPolicy.canView(DemoTicketScope.REQUESTER, processingOther, 100L));
        assertFalse(DemoTicketPolicy.canView(DemoTicketScope.REQUESTER, processingOther, 101L));
        assertFalse(DemoTicketPolicy.canView(DemoTicketScope.NONE, pending, 100L));
        assertFalse(DemoTicketPolicy.canView(null, pending, 100L));
        assertFalse(DemoTicketPolicy.canView(DemoTicketScope.ALL, null, 100L));
        assertFalse(DemoTicketPolicy.canView(DemoTicketScope.REQUESTER, processingOther, null));
    }

    @Test
    void canEditOnlyOwnerWhilePendingIncludingAdmin()
    {
        assertTrue(DemoTicketPolicy.canEdit(ticket("pending", 100L, null), 100L));
        // 管理员对他人待受理工单也不行；自身是申请人时可以
        assertFalse(DemoTicketPolicy.canEdit(ticket("pending", 100L, null), 1L));
        assertTrue(DemoTicketPolicy.canEdit(ticket("pending", 1L, null), 1L));
        assertFalse(DemoTicketPolicy.canEdit(ticket("pending", 100L, null), 101L));
        assertFalse(DemoTicketPolicy.canEdit(ticket("processing", 100L, 300L), 100L));
        assertFalse(DemoTicketPolicy.canEdit(ticket("completed", 100L, 300L), 100L));
        assertFalse(DemoTicketPolicy.canEdit(ticket("rejected", 100L, null), 100L));
        assertFalse(DemoTicketPolicy.canEdit(ticket("cancelled", 100L, null), 100L));
    }

    @Test
    void canCancelOwnerOrAdminOnlyWhilePending()
    {
        DemoTicket pending = ticket("pending", 100L, null);
        assertTrue(DemoTicketPolicy.canCancel(pending, 100L, false));
        assertTrue(DemoTicketPolicy.canCancel(pending, 1L, true));
        assertTrue(DemoTicketPolicy.canCancel(pending, null, true));
        assertFalse(DemoTicketPolicy.canCancel(pending, 300L, false));
        assertFalse(DemoTicketPolicy.canCancel(pending, 1L, false));
        for (String terminal : Arrays.asList("processing", "completed", "rejected", "cancelled"))
        {
            assertFalse(DemoTicketPolicy.canCancel(ticket(terminal, 100L, 300L), 100L, false), terminal);
            assertFalse(DemoTicketPolicy.canCancel(ticket(terminal, 100L, 300L), 1L, true), terminal);
        }
    }

    @Test
    void canCompleteHandlerOwnerOrAdminWhileProcessing()
    {
        DemoTicket processing = ticket("processing", 100L, 300L);
        assertTrue(DemoTicketPolicy.canComplete(processing, 300L, false));
        assertTrue(DemoTicketPolicy.canComplete(processing, 1L, true));
        assertTrue(DemoTicketPolicy.canComplete(processing, null, true));
        assertFalse(DemoTicketPolicy.canComplete(processing, 100L, false));
        assertFalse(DemoTicketPolicy.canComplete(processing, 301L, false));
        // 即使 handler_id 等于当前用户，非处理中（终态/待受理）也不可完成
        for (String status : Arrays.asList("pending", "completed", "rejected", "cancelled"))
        {
            assertFalse(DemoTicketPolicy.canComplete(ticket(status, 100L, 300L), 300L, false), status);
            assertFalse(DemoTicketPolicy.canComplete(ticket(status, 100L, 300L), 1L, true), status);
        }
        assertFalse(DemoTicketPolicy.canComplete(null, 1L, true));
    }
}
