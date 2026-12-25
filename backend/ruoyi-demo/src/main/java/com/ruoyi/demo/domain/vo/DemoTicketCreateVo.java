package com.ruoyi.demo.domain.vo;

import java.io.Serializable;

/**
 * 提交工单返回：仅暴露新工单的主键与业务编号。主键以字符串返回，避免前端精度丢失。
 */
public class DemoTicketCreateVo implements Serializable
{
    private static final long serialVersionUID = 1L;

    private final String ticketId;
    private final String ticketNo;

    public DemoTicketCreateVo(Long ticketId, String ticketNo)
    {
        this.ticketId = ticketId == null ? null : String.valueOf(ticketId);
        this.ticketNo = ticketNo;
    }

    public String getTicketId()
    {
        return ticketId;
    }

    public String getTicketNo()
    {
        return ticketNo;
    }
}
