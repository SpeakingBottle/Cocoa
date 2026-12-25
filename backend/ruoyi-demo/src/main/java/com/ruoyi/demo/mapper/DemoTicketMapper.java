package com.ruoyi.demo.mapper;

import java.util.Date;
import java.util.List;
import org.apache.ibatis.annotations.Param;
import com.ruoyi.demo.domain.DemoTicket;
import com.ruoyi.demo.domain.dto.DemoTicketQuery;
import com.ruoyi.demo.domain.vo.DemoTicketVo;

/**
 * 示例工单表数据访问。数据范围、状态与归属条件均写入 SQL，避免仅依赖前端或内存过滤。
 */
public interface DemoTicketMapper
{
    List<DemoTicketVo> selectTicketList(@Param("q") DemoTicketQuery query,
            @Param("scope") String scope, @Param("scopeUserId") Long scopeUserId);

    DemoTicketVo selectTicketVoById(@Param("ticketId") Long ticketId,
            @Param("scope") String scope, @Param("scopeUserId") Long scopeUserId);

    DemoTicket selectTicketById(@Param("ticketId") Long ticketId);

    int insertTicket(DemoTicket ticket);

    int updateDemoTicket(DemoTicket ticket);

    int updateDemoTicketStatus(@Param("ticketId") Long ticketId,
            @Param("fromStatus") String fromStatus,
            @Param("toStatus") String toStatus,
            @Param("updateBy") String updateBy,
            @Param("updateTime") Date updateTime,
            @Param("handlerId") Long handlerId,
            @Param("applicantId") Long applicantId,
            @Param("expectedHandlerId") Long expectedHandlerId);
}
