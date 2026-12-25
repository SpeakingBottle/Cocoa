package com.ruoyi.demo.domain.vo;

import java.io.Serializable;
import com.fasterxml.jackson.databind.annotation.JsonSerialize;
import com.fasterxml.jackson.databind.ser.std.ToStringSerializer;

/**
 * 提交工单返回：仅暴露新工单的主键与业务编号。
 */
public class DemoTicketCreateVo implements Serializable
{
    private static final long serialVersionUID = 1L;

    @JsonSerialize(using = ToStringSerializer.class)
    private final Long ticketId;
    private final String ticketNo;

    public DemoTicketCreateVo(Long ticketId, String ticketNo)
    {
        this.ticketId = ticketId;
        this.ticketNo = ticketNo;
    }

    public Long getTicketId()
    {
        return ticketId;
    }

    public String getTicketNo()
    {
        return ticketNo;
    }
}
