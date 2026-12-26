package com.ruoyi.demo.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.ArgumentMatchers.isNull;
import static org.mockito.Mockito.mockStatic;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.List;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.MockedStatic;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;
import com.ruoyi.common.core.domain.entity.SysRole;
import com.ruoyi.common.core.domain.entity.SysUser;
import com.ruoyi.common.core.domain.model.LoginUser;
import com.ruoyi.common.utils.SecurityUtils;
import com.ruoyi.demo.domain.DemoTicket;
import com.ruoyi.demo.domain.DemoTicketLog;
import com.ruoyi.demo.domain.dto.DemoTicketActionRequest;
import com.ruoyi.demo.domain.dto.DemoTicketCreateRequest;
import com.ruoyi.demo.domain.dto.DemoTicketQuery;
import com.ruoyi.demo.domain.dto.DemoTicketUpdateRequest;
import com.ruoyi.demo.domain.vo.DemoTicketCreateVo;
import com.ruoyi.demo.domain.vo.DemoTicketDetailVo;
import com.ruoyi.demo.domain.vo.DemoTicketLogVo;
import com.ruoyi.demo.domain.vo.DemoTicketVo;
import com.ruoyi.demo.exception.DemoTicketException;
import com.ruoyi.demo.mapper.DemoTicketLogMapper;
import com.ruoyi.demo.mapper.DemoTicketMapper;
import com.ruoyi.demo.service.impl.DemoTicketServiceImpl;
import com.ruoyi.system.service.ISysDictDataService;

/**
 * 服务层单测：mock mapper / Redis / 字典，静态 mock 若依 SecurityUtils 注入登录身份。
 * SQL 数据范围、CAS 条件与半开日期区间另由 DemoMapper XML 审阅与 MySQL 语法验证覆盖。
 */
@ExtendWith(MockitoExtension.class)
class DemoTicketServiceImplTest
{
    @Mock
    private DemoTicketMapper ticketMapper;
    @Mock
    private DemoTicketLogMapper ticketLogMapper;
    @Mock
    private ISysDictDataService dictDataService;
    @Mock
    private StringRedisTemplate stringRedisTemplate;
    @Mock
    private ValueOperations<String, String> valueOperations;
    @InjectMocks
    private DemoTicketServiceImpl service;

    private MockedStatic<SecurityUtils> security;

    @BeforeEach
    void openSecurity()
    {
        security = mockStatic(SecurityUtils.class);
    }

    @AfterEach
    void closeSecurity()
    {
        security.close();
    }

    private void loginAs(long userId, String username, boolean admin, String... roleKeys)
    {
        SysUser user = new SysUser();
        user.setUserId(userId);
        user.setEmployeeId(username);
        user.setNickName(username);
        List<SysRole> roles = new ArrayList<>();
        for (String roleKey : roleKeys)
        {
            SysRole role = new SysRole();
            role.setRoleKey(roleKey);
            roles.add(role);
        }
        user.setRoles(roles);
        LoginUser loginUser = new LoginUser(userId, 100L, user, Collections.emptySet());
        security.when(SecurityUtils::getLoginUser).thenReturn(loginUser);
        security.when(() -> SecurityUtils.isAdmin(userId)).thenReturn(admin);
    }

    private DemoTicket ticket(long id, String status, Long applicantId, Long handlerId)
    {
        DemoTicket ticket = new DemoTicket();
        ticket.setTicketId(id);
        ticket.setTicketNo("MT-20260101-0001");
        ticket.setTitle("原标题");
        ticket.setTicketType("fault");
        ticket.setPriority("medium");
        ticket.setStatus(status);
        ticket.setDescription("原描述");
        ticket.setApplicantId(applicantId);
        ticket.setHandlerId(handlerId);
        return ticket;
    }

    private DemoTicketException expectDemoError(org.junit.jupiter.api.function.Executable executable)
    {
        return assertThrows(DemoTicketException.class, executable);
    }

    private DemoTicketCreateRequest createRequest()
    {
        DemoTicketCreateRequest request = new DemoTicketCreateRequest();
        request.setTitle("  无法访问报表页面  ");
        request.setTicketType("fault");
        request.setPriority("high");
        request.setDescription("  点击查询后提示服务异常，已重试两次。  ");
        request.setExpectedDate(LocalDate.now().plusDays(1));
        return request;
    }

    private void stubSubmitDictionaries()
    {
        when(dictDataService.selectDictLabel("demo_ticket_type", "fault")).thenReturn("故障报修");
        when(dictDataService.selectDictLabel("demo_ticket_priority", "high")).thenReturn("高");
    }

    @Test
    void submitGeneratesPendingTicketAndSubmitLog()
    {
        loginAs(100L, "alice", false, "demo_requester");
        stubSubmitDictionaries();
        when(stringRedisTemplate.opsForValue()).thenReturn(valueOperations);
        when(valueOperations.increment(anyString())).thenReturn(1L);
        when(ticketMapper.insertTicket(any(DemoTicket.class))).thenAnswer(invocation -> {
            DemoTicket inserted = invocation.getArgument(0);
            inserted.setTicketId(9001L);
            return 1;
        });
        when(ticketLogMapper.insertLog(any(DemoTicketLog.class))).thenReturn(1);

        DemoTicketCreateVo created = service.submitTicket(createRequest());

        assertEquals("9001", created.getTicketId());
        assertEquals("MT-" + LocalDate.now().format(DateTimeFormatter.ofPattern("yyyyMMdd")) + "-0001",
                created.getTicketNo());
        ArgumentCaptor<DemoTicket> ticketCaptor = ArgumentCaptor.forClass(DemoTicket.class);
        verify(ticketMapper).insertTicket(ticketCaptor.capture());
        DemoTicket inserted = ticketCaptor.getValue();
        assertEquals("pending", inserted.getStatus());
        assertNull(inserted.getHandlerId());
        assertEquals(100L, inserted.getApplicantId());
        assertEquals("fault", inserted.getTicketType());
        assertEquals("high", inserted.getPriority());
        assertEquals("无法访问报表页面", inserted.getTitle());
        assertEquals("点击查询后提示服务异常，已重试两次。", inserted.getDescription());
        assertEquals("alice", inserted.getCreateBy());
        assertEquals("alice", inserted.getUpdateBy());
        assertNotNull(inserted.getCreateTime());
        assertEquals(inserted.getCreateTime(), inserted.getUpdateTime());

        String redisKey = "mousse:demo:ticket:no:" + LocalDate.now().format(DateTimeFormatter.ofPattern("yyyyMMdd"));
        verify(valueOperations).increment(redisKey);
        verify(stringRedisTemplate).expire(redisKey, 48L, TimeUnit.HOURS);

        ArgumentCaptor<DemoTicketLog> logCaptor = ArgumentCaptor.forClass(DemoTicketLog.class);
        verify(ticketLogMapper).insertLog(logCaptor.capture());
        DemoTicketLog entry = logCaptor.getValue();
        assertEquals(9001L, entry.getTicketId());
        assertEquals("submit", entry.getAction());
        assertNull(entry.getFromStatus());
        assertEquals("pending", entry.getToStatus());
        assertEquals(100L, entry.getOperatorId());
        assertNull(entry.getRemark());
        assertNotNull(entry.getCreateTime());
    }

    @Test
    void submitRetriesOnceWhenTicketNumberCollides()
    {
        loginAs(100L, "alice", false, "demo_requester");
        stubSubmitDictionaries();
        when(stringRedisTemplate.opsForValue()).thenReturn(valueOperations);
        when(valueOperations.increment(anyString())).thenReturn(1L, 2L);
        when(ticketMapper.insertTicket(any(DemoTicket.class)))
                .thenThrow(new DuplicateKeyException("uk_ticket_no"))
                .thenAnswer(invocation -> {
                    DemoTicket inserted = invocation.getArgument(0);
                    inserted.setTicketId(9002L);
                    return 1;
                });
        when(ticketLogMapper.insertLog(any(DemoTicketLog.class))).thenReturn(1);

        DemoTicketCreateVo created = service.submitTicket(createRequest());

        assertTrue(created.getTicketNo().endsWith("-0002"));
        verify(ticketMapper, times(2)).insertTicket(any(DemoTicket.class));
        verify(valueOperations, times(2)).increment(anyString());
        // 只有首次 INCR 返回 1 时设置 48 小时过期，重试取号不重复续期
        verify(stringRedisTemplate, times(1)).expire(anyString(), eq(48L), eq(TimeUnit.HOURS));
        verify(ticketLogMapper).insertLog(any(DemoTicketLog.class));
    }

    @Test
    void submitRejectsInvalidDictionaryValue()
    {
        loginAs(100L, "alice", false, "demo_requester");
        when(dictDataService.selectDictLabel("demo_ticket_type", "fault")).thenReturn(null);
        DemoTicketCreateRequest request = createRequest();

        DemoTicketException error = expectDemoError(() -> service.submitTicket(request));

        assertEquals(400, error.getCode());
        assertEquals("工单类型不合法", error.getMessage());
        verify(ticketMapper, never()).insertTicket(any(DemoTicket.class));
    }

    @Test
    void illegalTransitionReturns409WithoutUpdateOrLog()
    {
        loginAs(1L, "admin", true, "admin");
        DemoTicket completed = ticket(10L, "completed", 100L, 300L);
        when(ticketMapper.selectTicketById(10L)).thenReturn(completed);

        DemoTicketException error = expectDemoError(() -> service.acceptTicket(10L));

        assertEquals(409, error.getCode());
        assertEquals("当前工单状态不允许受理", error.getMessage());
        verify(ticketMapper, never()).updateDemoTicketStatus(anyLong(), anyString(), anyString(), anyString(),
                any(Date.class), any(), any(), any());
        verify(ticketLogMapper, never()).insertLog(any(DemoTicketLog.class));
    }

    @Test
    void editOtherApplicantsPendingTicketIsForbiddenEvenForAdmin()
    {
        loginAs(1L, "admin", true, "admin");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "pending", 100L, null));
        DemoTicketUpdateRequest request = new DemoTicketUpdateRequest();
        request.setTitle("管理员试图修改");
        request.setPriority("low");
        request.setDescription("描述");

        DemoTicketException error = expectDemoError(() -> service.updateTicket(10L, request));

        assertEquals(403, error.getCode());
        assertEquals("仅申请人本人可编辑该工单", error.getMessage());
        verify(ticketMapper, never()).updateDemoTicket(any(DemoTicket.class));
    }

    @Test
    void editKeepsUnchangedHistoricalExpectedDateAndNeverWritesLog()
    {
        loginAs(100L, "alice", false, "demo_requester");
        DemoTicket pending = ticket(10L, "pending", 100L, null);
        LocalDate historical = LocalDate.now().minusDays(3);
        pending.setExpectedDate(historical);
        when(ticketMapper.selectTicketById(10L)).thenReturn(pending);
        when(dictDataService.selectDictLabel("demo_ticket_priority", "low")).thenReturn("低");
        when(ticketMapper.updateDemoTicket(any(DemoTicket.class))).thenReturn(1);
        DemoTicketUpdateRequest request = new DemoTicketUpdateRequest();
        request.setTitle("  修改后的标题  ");
        request.setPriority("low");
        request.setDescription("  修改后的描述  ");
        request.setExpectedDate(historical);

        service.updateTicket(10L, request);

        ArgumentCaptor<DemoTicket> captor = ArgumentCaptor.forClass(DemoTicket.class);
        verify(ticketMapper).updateDemoTicket(captor.capture());
        DemoTicket update = captor.getValue();
        assertEquals(10L, update.getTicketId());
        assertEquals(100L, update.getApplicantId());
        assertEquals("修改后的标题", update.getTitle());
        assertEquals("low", update.getPriority());
        assertEquals("修改后的描述", update.getDescription());
        assertEquals(historical, update.getExpectedDate());
        assertEquals("alice", update.getUpdateBy());
        assertNotNull(update.getUpdateTime());
        verify(ticketLogMapper, never()).insertLog(any(DemoTicketLog.class));
    }

    @Test
    void editChangedExpectedDateInPastIsRejected()
    {
        loginAs(100L, "alice", false, "demo_requester");
        DemoTicket pending = ticket(10L, "pending", 100L, null);
        pending.setExpectedDate(LocalDate.now().minusDays(3));
        when(ticketMapper.selectTicketById(10L)).thenReturn(pending);
        when(dictDataService.selectDictLabel("demo_ticket_priority", "low")).thenReturn("低");
        DemoTicketUpdateRequest request = new DemoTicketUpdateRequest();
        request.setTitle("标题");
        request.setPriority("low");
        request.setDescription("描述");
        request.setExpectedDate(LocalDate.now().minusDays(1));

        DemoTicketException error = expectDemoError(() -> service.updateTicket(10L, request));

        assertEquals(400, error.getCode());
        assertEquals("期望完成日期不得早于今天", error.getMessage());
        verify(ticketMapper, never()).updateDemoTicket(any(DemoTicket.class));
    }

    @Test
    void rejectWithBlankReasonReturns400AndWritesNothing()
    {
        loginAs(20L, "manager", false, "demo_manager");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "pending", 100L, null));
        DemoTicketActionRequest request = new DemoTicketActionRequest();
        request.setRemark("   \t  ");

        DemoTicketException error = expectDemoError(() -> service.rejectTicket(10L, request));

        assertEquals(400, error.getCode());
        assertEquals("驳回原因不能为空", error.getMessage());
        verify(ticketMapper, never()).updateDemoTicketStatus(anyLong(), anyString(), anyString(), anyString(),
                any(Date.class), any(), any(), any());
        verify(ticketLogMapper, never()).insertLog(any(DemoTicketLog.class));
    }

    @Test
    void rejectTrimsReasonAndWritesRejectedLog()
    {
        loginAs(20L, "manager", false, "demo_manager");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "pending", 100L, null));
        when(ticketMapper.updateDemoTicketStatus(eq(10L), eq("pending"), eq("rejected"), eq("manager"),
                any(Date.class), isNull(), isNull(), isNull())).thenReturn(1);
        when(ticketLogMapper.insertLog(any(DemoTicketLog.class))).thenReturn(1);
        DemoTicketActionRequest request = new DemoTicketActionRequest();
        request.setRemark("  信息不完整，请补充截图  ");

        service.rejectTicket(10L, request);

        ArgumentCaptor<DemoTicketLog> captor = ArgumentCaptor.forClass(DemoTicketLog.class);
        verify(ticketLogMapper).insertLog(captor.capture());
        assertEquals("reject", captor.getValue().getAction());
        assertEquals("pending", captor.getValue().getFromStatus());
        assertEquals("rejected", captor.getValue().getToStatus());
        assertEquals("信息不完整，请补充截图", captor.getValue().getRemark());
    }

    @Test
    void acceptWritesCurrentHandlerAndAcceptLog()
    {
        loginAs(30L, "bob", false, "demo_handler");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "pending", 100L, null));
        when(ticketMapper.updateDemoTicketStatus(eq(10L), eq("pending"), eq("processing"), eq("bob"),
                any(Date.class), eq(30L), isNull(), isNull())).thenReturn(1);
        when(ticketLogMapper.insertLog(any(DemoTicketLog.class))).thenReturn(1);

        service.acceptTicket(10L);

        verify(ticketMapper).updateDemoTicketStatus(eq(10L), eq("pending"), eq("processing"), eq("bob"),
                any(Date.class), eq(30L), isNull(), isNull());
        ArgumentCaptor<DemoTicketLog> captor = ArgumentCaptor.forClass(DemoTicketLog.class);
        verify(ticketLogMapper).insertLog(captor.capture());
        DemoTicketLog entry = captor.getValue();
        assertEquals("accept", entry.getAction());
        assertEquals("pending", entry.getFromStatus());
        assertEquals("processing", entry.getToStatus());
        assertEquals(30L, entry.getOperatorId());
        assertNull(entry.getRemark());
    }

    @Test
    void completeIsAllowedForCurrentHandler()
    {
        loginAs(30L, "bob", false, "demo_handler");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "processing", 100L, 30L));
        when(ticketMapper.updateDemoTicketStatus(eq(10L), eq("processing"), eq("completed"), eq("bob"),
                any(Date.class), isNull(), isNull(), eq(30L))).thenReturn(1);
        when(ticketLogMapper.insertLog(any(DemoTicketLog.class))).thenReturn(1);
        DemoTicketActionRequest request = new DemoTicketActionRequest();
        request.setRemark("  已恢复并验证  ");

        service.completeTicket(10L, request);

        verify(ticketMapper).updateDemoTicketStatus(eq(10L), eq("processing"), eq("completed"), eq("bob"),
                any(Date.class), isNull(), isNull(), eq(30L));
        ArgumentCaptor<DemoTicketLog> captor = ArgumentCaptor.forClass(DemoTicketLog.class);
        verify(ticketLogMapper).insertLog(captor.capture());
        assertEquals("complete", captor.getValue().getAction());
        assertEquals("已恢复并验证", captor.getValue().getRemark());
    }

    @Test
    void completeByOtherHandlerIsForbiddenAndWritesNothing()
    {
        loginAs(31L, "carol", false, "demo_handler");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "processing", 100L, 30L));

        DemoTicketException error = expectDemoError(() -> service.completeTicket(10L, null));

        assertEquals(403, error.getCode());
        verify(ticketMapper, never()).updateDemoTicketStatus(anyLong(), anyString(), anyString(), anyString(),
                any(Date.class), any(), any(), any());
        verify(ticketLogMapper, never()).insertLog(any(DemoTicketLog.class));
    }

    @Test
    void adminMayCompleteOnBehalfWithoutChangingHandler()
    {
        loginAs(1L, "admin", true, "admin");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "processing", 100L, 30L));
        when(ticketMapper.updateDemoTicketStatus(eq(10L), eq("processing"), eq("completed"), eq("admin"),
                any(Date.class), isNull(), isNull(), isNull())).thenReturn(1);
        when(ticketLogMapper.insertLog(any(DemoTicketLog.class))).thenReturn(1);

        service.completeTicket(10L, new DemoTicketActionRequest());

        verify(ticketMapper).updateDemoTicketStatus(eq(10L), eq("processing"), eq("completed"), eq("admin"),
                any(Date.class), isNull(), isNull(), isNull());
        ArgumentCaptor<DemoTicketLog> captor = ArgumentCaptor.forClass(DemoTicketLog.class);
        verify(ticketLogMapper).insertLog(captor.capture());
        assertEquals(1L, captor.getValue().getOperatorId());
        assertNull(captor.getValue().getRemark());
    }

    @Test
    void adminMayCancelAnyPendingTicket()
    {
        loginAs(1L, "admin", true, "admin");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "pending", 100L, null));
        when(ticketMapper.updateDemoTicketStatus(eq(10L), eq("pending"), eq("cancelled"), eq("admin"),
                any(Date.class), isNull(), isNull(), isNull())).thenReturn(1);
        when(ticketLogMapper.insertLog(any(DemoTicketLog.class))).thenReturn(1);
        DemoTicketActionRequest request = new DemoTicketActionRequest();
        request.setRemark("重复提交");

        service.cancelTicket(10L, request);

        verify(ticketMapper).updateDemoTicketStatus(eq(10L), eq("pending"), eq("cancelled"), eq("admin"),
                any(Date.class), isNull(), isNull(), isNull());
        ArgumentCaptor<DemoTicketLog> captor = ArgumentCaptor.forClass(DemoTicketLog.class);
        verify(ticketLogMapper).insertLog(captor.capture());
        assertEquals("cancel", captor.getValue().getAction());
        assertEquals("重复提交", captor.getValue().getRemark());
    }

    @Test
    void detailOutsideDataScopeReturns403WithoutReadingContent()
    {
        loginAs(100L, "alice", false, "demo_requester");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "pending", 200L, null));

        DemoTicketException error = expectDemoError(() -> service.selectTicketDetail(10L));

        assertEquals(403, error.getCode());
        assertEquals("无权访问该工单", error.getMessage());
        verify(ticketMapper, never()).selectTicketVoById(anyLong(), anyString(), any());
        verify(ticketLogMapper, never()).selectLogsByTicketId(anyLong());
    }

    @Test
    void detailOfMissingTicketReturns404()
    {
        loginAs(100L, "alice", false, "demo_requester");
        when(ticketMapper.selectTicketById(999L)).thenReturn(null);

        DemoTicketException error = expectDemoError(() -> service.selectTicketDetail(999L));

        assertEquals(404, error.getCode());
        assertEquals("工单不存在或已不可用", error.getMessage());
        verify(ticketMapper, never()).selectTicketVoById(anyLong(), anyString(), any());
    }

    @Test
    void detailReturnsVoAndTimelineWithinScope()
    {
        loginAs(100L, "alice", false, "demo_requester");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "processing", 100L, 30L));
        DemoTicketVo vo = new DemoTicketVo();
        vo.setTicketId("10");
        vo.setDescription("完整的问题描述");
        List<DemoTicketLogVo> logs = new ArrayList<>();
        DemoTicketLogVo first = new DemoTicketLogVo();
        first.setLogId("501");
        logs.add(first);
        when(ticketMapper.selectTicketVoById(10L, "REQUESTER", 100L)).thenReturn(vo);
        when(ticketLogMapper.selectLogsByTicketId(10L)).thenReturn(logs);

        DemoTicketDetailVo detail = service.selectTicketDetail(10L);

        assertSame(vo, detail.getTicket());
        assertSame(logs, detail.getLogs());
        assertEquals("完整的问题描述", detail.getTicket().getDescription());
    }

    @Test
    void zeroAffectedRowsIsConflictAndDoesNotWriteLog()
    {
        loginAs(30L, "bob", false, "demo_handler");
        when(ticketMapper.selectTicketById(10L)).thenReturn(ticket(10L, "pending", 100L, null));
        when(ticketMapper.updateDemoTicketStatus(eq(10L), eq("pending"), eq("processing"), eq("bob"),
                any(Date.class), eq(30L), isNull(), isNull())).thenReturn(0);

        DemoTicketException error = expectDemoError(() -> service.acceptTicket(10L));

        assertEquals(409, error.getCode());
        assertEquals("工单状态已变更，请刷新后重试", error.getMessage());
        verify(ticketMapper, never()).updateDemoTicket(any(DemoTicket.class));
        verify(ticketLogMapper, never()).insertLog(any(DemoTicketLog.class));
    }

    @Test
    void requesterListUsesOnlyOwnScopeAndNormalizesFilters()
    {
        loginAs(100L, "alice", false, "demo_requester", "demo_manager");
        DemoTicketQuery query = new DemoTicketQuery();
        query.setTitle("  报表  ");
        query.setBeginDate(LocalDate.of(2026, 1, 1));
        query.setEndDate(LocalDate.of(2026, 1, 31));
        when(ticketMapper.selectTicketList(query, "ALL", 100L)).thenReturn(Collections.emptyList());

        service.selectTicketList(query);

        assertEquals("报表", query.getTitle());
        verify(ticketMapper).selectTicketList(query, "ALL", 100L);
    }

    @Test
    void listRejectsReversedDateRangeAndUnknownRoleGetsEmptyScope()
    {
        loginAs(50L, "legacy_role", false, "legacy_role");
        DemoTicketQuery reversed = new DemoTicketQuery();
        reversed.setBeginDate(LocalDate.of(2026, 2, 1));
        reversed.setEndDate(LocalDate.of(2026, 1, 31));
        assertEquals(400, expectDemoError(() -> service.selectTicketList(reversed)).getCode());
        verify(ticketMapper, never()).selectTicketList(any(), anyString(), any());

        DemoTicketQuery normal = new DemoTicketQuery();
        assertTrue(service.selectTicketList(normal).isEmpty());
        verify(ticketMapper, never()).selectTicketList(any(), anyString(), any());
    }
}
