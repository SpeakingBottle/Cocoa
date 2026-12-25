package com.ruoyi.demo.domain.vo;

import java.io.Serializable;
import java.util.List;

/**
 * 示例工单详情：主字段与按 log_id 升序排列的流转记录。
 */
public class DemoTicketDetailVo implements Serializable
{
    private static final long serialVersionUID = 1L;

    private DemoTicketVo ticket;
    private List<DemoTicketLogVo> logs;

    public DemoTicketDetailVo()
    {
    }

    public DemoTicketDetailVo(DemoTicketVo ticket, List<DemoTicketLogVo> logs)
    {
        this.ticket = ticket;
        this.logs = logs;
    }

    public DemoTicketVo getTicket()
    {
        return ticket;
    }

    public void setTicket(DemoTicketVo ticket)
    {
        this.ticket = ticket;
    }

    public List<DemoTicketLogVo> getLogs()
    {
        return logs;
    }

    public void setLogs(List<DemoTicketLogVo> logs)
    {
        this.logs = logs;
    }
}
