package com.ruoyi.demo.mapper;

import java.util.List;
import org.apache.ibatis.annotations.Param;
import com.ruoyi.demo.domain.DemoTicketLog;
import com.ruoyi.demo.domain.vo.DemoTicketLogVo;

/**
 * 示例工单流转日志数据访问。仅追加与按工单查询，不提供更新、删除。
 */
public interface DemoTicketLogMapper
{
    int insertLog(DemoTicketLog log);

    List<DemoTicketLogVo> selectLogsByTicketId(@Param("ticketId") Long ticketId);
}
