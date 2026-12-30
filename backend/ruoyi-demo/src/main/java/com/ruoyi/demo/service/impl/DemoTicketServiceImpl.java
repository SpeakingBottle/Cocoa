package com.ruoyi.demo.service.impl;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.List;
import java.util.Objects;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import com.ruoyi.common.core.domain.entity.SysRole;
import com.ruoyi.common.core.domain.entity.SysUser;
import com.ruoyi.common.core.domain.model.LoginUser;
import com.ruoyi.common.utils.SecurityUtils;
import com.ruoyi.common.utils.StringUtils;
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
import com.ruoyi.demo.service.DemoTicketPolicy;
import com.ruoyi.demo.service.DemoTicketScope;
import com.ruoyi.demo.service.IDemoTicketService;
import com.ruoyi.system.service.ISysDictDataService;

/**
 * 示例工单核心业务。演示三层校验：
 * 方法权限标识（控制器 @PreAuthorize）→ 服务端数据范围/归属 → 状态与 CAS 条件更新。
 */
@Service
public class DemoTicketServiceImpl implements IDemoTicketService
{
    private static final Logger log = LoggerFactory.getLogger(DemoTicketServiceImpl.class);

    public static final String DICT_TYPE = "demo_ticket_type";
    public static final String DICT_PRIORITY = "demo_ticket_priority";

    private static final String ACTION_SUBMIT = "submit";
    private static final String ACTION_CANCEL = "cancel";
    private static final String ACTION_ACCEPT = "accept";
    private static final String ACTION_REJECT = "reject";
    private static final String ACTION_COMPLETE = "complete";

    private static final String KEY_PREFIX = "mousse:demo:ticket:no:";
    private static final long TICKET_NO_TTL_HOURS = 48L;
    private static final int TICKET_NO_DAILY_MAX = 9999;
    private static final DateTimeFormatter DAY_FORMAT = DateTimeFormatter.ofPattern("yyyyMMdd");

    private static final String MSG_NOT_FOUND = "工单不存在或已不可用";
    private static final String MSG_NO_ACCESS = "无权访问该工单";
    private static final String MSG_STATE_CONFLICT = "当前工单状态不允许该操作";
    private static final String MSG_CONCURRENT_CONFLICT = "工单状态已变更，请刷新后重试";

    @Autowired
    private DemoTicketMapper ticketMapper;

    @Autowired
    private DemoTicketLogMapper ticketLogMapper;

    @Autowired
    private ISysDictDataService dictDataService;

    @Autowired
    private StringRedisTemplate stringRedisTemplate;

    @Override
    public List<DemoTicketVo> selectTicketList(DemoTicketQuery query)
    {
        DemoTicketQuery normalized = normalizeQuery(query);
        UserContext user = currentUser();
        DemoTicketScope scope = DemoTicketPolicy.resolveScope(user.roleKeys(), user.admin());
        // 无范围直接返回空列表，不执行无意义的 SQL；分页总数由 PageHelper 对空列表给出 0。
        if (scope == DemoTicketScope.NONE)
        {
            return Collections.emptyList();
        }
        return ticketMapper.selectTicketList(normalized, scope.name(), user.userId());
    }

    @Override
    public DemoTicketDetailVo selectTicketDetail(Long ticketId)
    {
        UserContext user = currentUser();
        DemoTicket ticket = requireExisting(ticketId);
        DemoTicketScope scope = DemoTicketPolicy.resolveScope(user.roleKeys(), user.admin());
        if (!DemoTicketPolicy.canView(scope, ticket, user.userId()))
        {
            throw new DemoTicketException(403, MSG_NO_ACCESS);
        }
        // 详情 SQL 同样带范围条件，防止仅凭 ID 越权读取全文
        DemoTicketVo vo = ticketMapper.selectTicketVoById(ticketId, scope.name(), user.userId());
        if (vo == null)
        {
            throw new DemoTicketException(403, MSG_NO_ACCESS);
        }
        List<DemoTicketLogVo> logs = ticketLogMapper.selectLogsByTicketId(ticketId);
        return new DemoTicketDetailVo(vo, logs == null ? Collections.emptyList() : logs);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public DemoTicketCreateVo submitTicket(DemoTicketCreateRequest request)
    {
        if (request == null)
        {
            throw new DemoTicketException(400, "请求参数不能为空");
        }
        UserContext user = currentUser();
        String title = requireTitle(request.getTitle());
        String ticketType = requireTicketType(request.getTicketType());
        String priority = requirePriority(request.getPriority());
        String description = requireDescription(request.getDescription());
        requireNotPast(request.getExpectedDate(), LocalDate.now());

        Date now = new Date();
        DemoTicket ticket = new DemoTicket();
        ticket.setTitle(title);
        ticket.setTicketType(ticketType);
        ticket.setPriority(priority);
        ticket.setStatus(DemoTicketPolicy.STATUS_PENDING);
        ticket.setDescription(description);
        ticket.setApplicantId(user.userId());
        ticket.setHandlerId(null);
        ticket.setExpectedDate(request.getExpectedDate());
        ticket.setCreateBy(user.username());
        ticket.setCreateTime(now);
        ticket.setUpdateBy(user.username());
        ticket.setUpdateTime(now);

        insertWithRetry(ticket);
        appendLog(ticket.getTicketId(), ACTION_SUBMIT, null, DemoTicketPolicy.STATUS_PENDING,
                user.userId(), null, now);
        return new DemoTicketCreateVo(ticket.getTicketId(), ticket.getTicketNo());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void updateTicket(Long ticketId, DemoTicketUpdateRequest request)
    {
        if (request == null)
        {
            throw new DemoTicketException(400, "请求参数不能为空");
        }
        UserContext user = currentUser();
        DemoTicket ticket = requireExisting(ticketId);
        DemoTicketScope scope = DemoTicketPolicy.resolveScope(user.roleKeys(), user.admin());
        if (!DemoTicketPolicy.canView(scope, ticket, user.userId()))
        {
            throw new DemoTicketException(403, MSG_NO_ACCESS);
        }
        // 编辑归属严格限申请人本人：管理员查看/取消规则不放宽本条件
        if (!user.userId().equals(ticket.getApplicantId()))
        {
            throw new DemoTicketException(403, "仅申请人本人可编辑该工单");
        }
        if (!DemoTicketPolicy.STATUS_PENDING.equals(ticket.getStatus()))
        {
            throw new DemoTicketException(409, "当前工单状态不允许编辑");
        }
        if (!DemoTicketPolicy.canEdit(ticket, user.userId()))
        {
            throw new DemoTicketException(403, "仅申请人本人可编辑该工单");
        }

        String title = requireTitle(request.getTitle());
        String priority = requirePriority(request.getPriority());
        String description = requireDescription(request.getDescription());
        // 新填或改动的日期不得早于今天；历史日期未改动时允许原样保留
        if (!Objects.equals(request.getExpectedDate(), ticket.getExpectedDate()))
        {
            requireNotPast(request.getExpectedDate(), LocalDate.now());
        }

        Date now = new Date();
        DemoTicket update = new DemoTicket();
        update.setTicketId(ticketId);
        update.setApplicantId(user.userId());
        update.setTitle(title);
        update.setPriority(priority);
        update.setExpectedDate(request.getExpectedDate());
        update.setDescription(description);
        update.setUpdateBy(user.username());
        update.setUpdateTime(now);

        int rows = ticketMapper.updateDemoTicket(update);
        if (rows == 0)
        {
            throw new DemoTicketException(409, MSG_CONCURRENT_CONFLICT);
        }
        // 编辑不是流转动作：不写 demo_ticket_log
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void cancelTicket(Long ticketId, DemoTicketActionRequest request)
    {
        UserContext user = currentUser();
        DemoTicket ticket = requireExisting(ticketId);
        DemoTicketScope scope = DemoTicketPolicy.resolveScope(user.roleKeys(), user.admin());
        if (!DemoTicketPolicy.canView(scope, ticket, user.userId()))
        {
            throw new DemoTicketException(403, MSG_NO_ACCESS);
        }
        boolean admin = user.admin();
        if (!admin && !user.userId().equals(ticket.getApplicantId()))
        {
            throw new DemoTicketException(403, "仅申请人本人或管理员可取消该工单");
        }
        if (!DemoTicketPolicy.STATUS_PENDING.equals(ticket.getStatus()))
        {
            throw new DemoTicketException(409, "当前工单状态不允许取消");
        }
        if (!DemoTicketPolicy.canCancel(ticket, user.userId(), admin))
        {
            throw new DemoTicketException(403, "仅申请人本人或管理员可取消该工单");
        }
        String remark = normalizeRemark(request == null ? null : request.getRemark(), false, "取消原因");

        Date now = new Date();
        int rows = ticketMapper.updateDemoTicketStatus(ticketId, DemoTicketPolicy.STATUS_PENDING,
                DemoTicketPolicy.STATUS_CANCELLED, user.username(), now, null,
                admin ? null : user.userId(), null);
        requireTransition(rows);
        appendLog(ticketId, ACTION_CANCEL, DemoTicketPolicy.STATUS_PENDING,
                DemoTicketPolicy.STATUS_CANCELLED, user.userId(), remark, now);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void acceptTicket(Long ticketId)
    {
        UserContext user = currentUser();
        DemoTicket ticket = requireExisting(ticketId);
        DemoTicketScope scope = DemoTicketPolicy.resolveScope(user.roleKeys(), user.admin());
        if (!DemoTicketPolicy.canView(scope, ticket, user.userId()))
        {
            throw new DemoTicketException(403, MSG_NO_ACCESS);
        }
        if (!DemoTicketPolicy.STATUS_PENDING.equals(ticket.getStatus()))
        {
            throw new DemoTicketException(409, "当前工单状态不允许受理");
        }

        Date now = new Date();
        // handlerId 非空使 SQL 额外要求 handler_id is null；两个处理人同时受理时仅一人更新成功
        int rows = ticketMapper.updateDemoTicketStatus(ticketId, DemoTicketPolicy.STATUS_PENDING,
                DemoTicketPolicy.STATUS_PROCESSING, user.username(), now, user.userId(), null, null);
        requireTransition(rows);
        appendLog(ticketId, ACTION_ACCEPT, DemoTicketPolicy.STATUS_PENDING,
                DemoTicketPolicy.STATUS_PROCESSING, user.userId(), null, now);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void rejectTicket(Long ticketId, DemoTicketActionRequest request)
    {
        UserContext user = currentUser();
        DemoTicket ticket = requireExisting(ticketId);
        DemoTicketScope scope = DemoTicketPolicy.resolveScope(user.roleKeys(), user.admin());
        if (!DemoTicketPolicy.canView(scope, ticket, user.userId()))
        {
            throw new DemoTicketException(403, MSG_NO_ACCESS);
        }
        if (!DemoTicketPolicy.STATUS_PENDING.equals(ticket.getStatus()))
        {
            throw new DemoTicketException(409, "当前工单状态不允许驳回");
        }
        // 仅在状态允许驳回后校验原因：原因错误返回 400，不执行更新，不写日志
        String remark = normalizeRemark(request == null ? null : request.getRemark(), true, "驳回原因");

        Date now = new Date();
        int rows = ticketMapper.updateDemoTicketStatus(ticketId, DemoTicketPolicy.STATUS_PENDING,
                DemoTicketPolicy.STATUS_REJECTED, user.username(), now, null, null, null);
        requireTransition(rows);
        appendLog(ticketId, ACTION_REJECT, DemoTicketPolicy.STATUS_PENDING,
                DemoTicketPolicy.STATUS_REJECTED, user.userId(), remark, now);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void completeTicket(Long ticketId, DemoTicketActionRequest request)
    {
        UserContext user = currentUser();
        DemoTicket ticket = requireExisting(ticketId);
        DemoTicketScope scope = DemoTicketPolicy.resolveScope(user.roleKeys(), user.admin());
        if (!DemoTicketPolicy.canView(scope, ticket, user.userId()))
        {
            throw new DemoTicketException(403, MSG_NO_ACCESS);
        }
        boolean admin = user.admin();
        if (!admin && !user.userId().equals(ticket.getHandlerId()))
        {
            throw new DemoTicketException(403, "仅受理人可完成该工单");
        }
        if (!DemoTicketPolicy.STATUS_PROCESSING.equals(ticket.getStatus()))
        {
            throw new DemoTicketException(409, "当前工单状态不允许完成");
        }
        if (!DemoTicketPolicy.canComplete(ticket, user.userId(), admin))
        {
            throw new DemoTicketException(403, "仅受理人可完成该工单");
        }
        String remark = normalizeRemark(request == null ? null : request.getRemark(), false, "完成说明");

        Date now = new Date();
        // 非管理员必须仍是原受理人；管理员代办不校验也不改写 handler_id
        int rows = ticketMapper.updateDemoTicketStatus(ticketId, DemoTicketPolicy.STATUS_PROCESSING,
                DemoTicketPolicy.STATUS_COMPLETED, user.username(), now, null, null,
                admin ? null : user.userId());
        requireTransition(rows);
        appendLog(ticketId, ACTION_COMPLETE, DemoTicketPolicy.STATUS_PROCESSING,
                DemoTicketPolicy.STATUS_COMPLETED, user.userId(), remark, now);
    }

    // ---------------------------------------------------------------------
    // 编号、写入与校验辅助
    // ---------------------------------------------------------------------

    /**
     * 生成 MT-yyyyMMdd-NNNN。Redis INCR 成功但 expire 异常时本次提交失败，不插入任何数据。
     */
    private void insertWithRetry(DemoTicket ticket)
    {
        for (int attempt = 0; attempt < 2; attempt++)
        {
            ticket.setTicketId(null);
            ticket.setTicketNo(nextTicketNo());
            try
            {
                int rows = ticketMapper.insertTicket(ticket);
                if (rows != 1 || ticket.getTicketId() == null)
                {
                    throw new DemoTicketException(500, "工单提交失败，请稍后重试");
                }
                return;
            }
            catch (DuplicateKeyException e)
            {
                if (attempt == 1)
                {
                    log.error("示例工单编号连续冲突，ticketNo={}", ticket.getTicketNo(), e);
                    throw new DemoTicketException(409, "工单编号冲突，请重试");
                }
                log.warn("示例工单编号冲突，重新取号后重试一次，旧编号={}", ticket.getTicketNo());
            }
        }
    }

    private String nextTicketNo()
    {
        String day = LocalDate.now().format(DAY_FORMAT);
        String key = KEY_PREFIX + day;
        long sequence;
        try
        {
            ValueOperations<String, String> operations = stringRedisTemplate.opsForValue();
            Long counter = operations.increment(key);
            if (counter == null || counter <= 0)
            {
                throw new IllegalStateException("Redis INCR returned " + counter);
            }
            sequence = counter;
            if (sequence == 1L)
            {
                stringRedisTemplate.expire(key, TICKET_NO_TTL_HOURS, TimeUnit.HOURS);
            }
        }
        catch (RuntimeException e)
        {
            log.error("示例工单取号失败：Redis 计数器不可用", e);
            throw new DemoTicketException(500, "工单编号生成失败，请稍后重试");
        }
        if (sequence > TICKET_NO_DAILY_MAX)
        {
            throw new DemoTicketException(500, "当日工单编号已用尽，请稍后重试");
        }
        return "MT-" + day + "-" + String.format("%04d", sequence);
    }

    private void appendLog(Long ticketId, String action, String fromStatus, String toStatus,
            Long operatorId, String remark, Date now)
    {
        DemoTicketLog entry = new DemoTicketLog();
        entry.setTicketId(ticketId);
        entry.setAction(action);
        entry.setFromStatus(fromStatus);
        entry.setToStatus(toStatus);
        entry.setOperatorId(operatorId);
        entry.setRemark(remark);
        entry.setCreateTime(now);
        int rows = ticketLogMapper.insertLog(entry);
        if (rows != 1)
        {
            throw new DemoTicketException(500, "工单流转记录写入失败，请稍后重试");
        }
    }

    private void requireTransition(int rows)
    {
        if (rows == 0)
        {
            throw new DemoTicketException(409, MSG_CONCURRENT_CONFLICT);
        }
    }

    private DemoTicket requireExisting(Long ticketId)
    {
        if (ticketId == null)
        {
            throw new DemoTicketException(400, "工单ID不能为空");
        }
        DemoTicket ticket = ticketMapper.selectTicketById(ticketId);
        if (ticket == null)
        {
            throw new DemoTicketException(404, MSG_NOT_FOUND);
        }
        return ticket;
    }

    private DemoTicketQuery normalizeQuery(DemoTicketQuery source)
    {
        DemoTicketQuery query = source == null ? new DemoTicketQuery() : source;
        if (query.getPageNum() == null)
        {
            query.setPageNum(1);
        }
        if (query.getPageSize() == null)
        {
            query.setPageSize(10);
        }
        if (query.getPageNum() < 1)
        {
            throw new DemoTicketException(400, "页码必须大于 0");
        }
        if (query.getPageSize() < 1 || query.getPageSize() > 100)
        {
            throw new DemoTicketException(400, "每页条数必须在 1 到 100 之间");
        }
        if (query.getBeginDate() != null && query.getEndDate() != null
                && query.getBeginDate().isAfter(query.getEndDate()))
        {
            throw new DemoTicketException(400, "开始日期不能晚于结束日期");
        }
        query.setTicketNo(trimToNull(query.getTicketNo()));
        query.setTitle(trimToNull(query.getTitle()));
        query.setTicketType(trimToNull(query.getTicketType()));
        query.setPriority(trimToNull(query.getPriority()));
        query.setStatus(trimToNull(query.getStatus()));
        return query;
    }

    private String requireTitle(String raw)
    {
        String value = trimToNull(raw);
        if (value == null)
        {
            throw new DemoTicketException(400, "工单标题不能为空");
        }
        if (value.length() > 120)
        {
            throw new DemoTicketException(400, "工单标题不能超过120个字符");
        }
        return value;
    }

    private String requireDescription(String raw)
    {
        String value = trimToNull(raw);
        if (value == null)
        {
            throw new DemoTicketException(400, "问题描述不能为空");
        }
        if (value.length() > 2000)
        {
            throw new DemoTicketException(400, "问题描述不能超过2000个字符");
        }
        return value;
    }

    private String requireTicketType(String raw)
    {
        String value = trimToNull(raw);
        if (value == null)
        {
            throw new DemoTicketException(400, "工单类型不能为空");
        }
        if (value.length() > 20 || !isEnabledDictValue(DICT_TYPE, value))
        {
            throw new DemoTicketException(400, "工单类型不合法");
        }
        return value;
    }

    private String requirePriority(String raw)
    {
        String value = trimToNull(raw);
        if (value == null)
        {
            throw new DemoTicketException(400, "优先级不能为空");
        }
        if (value.length() > 20 || !isEnabledDictValue(DICT_PRIORITY, value))
        {
            throw new DemoTicketException(400, "工单优先级不合法");
        }
        return value;
    }

    private boolean isEnabledDictValue(String dictType, String dictValue)
    {
        // selectDictLabel 只返回启用状态（status='0'）的字典项，停用或删除的值视为不合法
        return StringUtils.isNotEmpty(dictDataService.selectDictLabel(dictType, dictValue));
    }

    private void requireNotPast(LocalDate expectedDate, LocalDate today)
    {
        if (expectedDate != null && expectedDate.isBefore(today))
        {
            throw new DemoTicketException(400, "期望完成日期不得早于今天");
        }
    }

    private String normalizeRemark(String raw, boolean required, String label)
    {
        String value = trimToNull(raw);
        if (required && value == null)
        {
            throw new DemoTicketException(400, label + "不能为空");
        }
        if (value != null && value.length() > 500)
        {
            throw new DemoTicketException(400, label + "不能超过500个字符");
        }
        return value;
    }

    private String trimToNull(String value)
    {
        if (value == null)
        {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }

    /**
     * 从若依安全上下文读取当前用户；角色集合只用于数据范围计算。
     */
    private UserContext currentUser()
    {
        LoginUser loginUser = SecurityUtils.getLoginUser();
        if (loginUser == null || loginUser.getUserId() == null || loginUser.getUser() == null)
        {
            throw new DemoTicketException(401, "登录状态已失效，请重新登录");
        }
        SysUser user = loginUser.getUser();
        List<String> roleKeys = new ArrayList<>();
        if (user.getRoles() != null)
        {
            for (SysRole role : user.getRoles())
            {
                if (role != null && StringUtils.isNotEmpty(role.getRoleKey()))
                {
                    roleKeys.add(role.getRoleKey());
                }
            }
        }
        String username = user.getEmployeeId();
        boolean admin = SecurityUtils.isAdmin(loginUser.getUserId())
                || roleKeys.contains(DemoTicketPolicy.ROLE_ADMIN);
        return new UserContext(loginUser.getUserId(), username, roleKeys, admin);
    }

    private record UserContext(Long userId, String username, List<String> roleKeys, boolean admin)
    {
    }
}
