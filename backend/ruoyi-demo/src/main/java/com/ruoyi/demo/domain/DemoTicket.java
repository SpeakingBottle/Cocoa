package com.ruoyi.demo.domain;

import java.time.LocalDate;
import com.ruoyi.common.core.domain.BaseEntity;

/**
 * 示例工单 demo_ticket。
 *
 * <p>该实体只用于服务端读写，直接返回给前端的字段见 {@code DemoTicketVo}。</p>
 */
public class DemoTicket extends BaseEntity
{
    private static final long serialVersionUID = 1L;

    private Long ticketId;
    private String ticketNo;
    private String title;
    private String ticketType;
    private String priority;
    private String status;
    private String description;
    private Long applicantId;
    private Long handlerId;
    private LocalDate expectedDate;

    public Long getTicketId()
    {
        return ticketId;
    }

    public void setTicketId(Long ticketId)
    {
        this.ticketId = ticketId;
    }

    public String getTicketNo()
    {
        return ticketNo;
    }

    public void setTicketNo(String ticketNo)
    {
        this.ticketNo = ticketNo;
    }

    public String getTitle()
    {
        return title;
    }

    public void setTitle(String title)
    {
        this.title = title;
    }

    public String getTicketType()
    {
        return ticketType;
    }

    public void setTicketType(String ticketType)
    {
        this.ticketType = ticketType;
    }

    public String getPriority()
    {
        return priority;
    }

    public void setPriority(String priority)
    {
        this.priority = priority;
    }

    public String getStatus()
    {
        return status;
    }

    public void setStatus(String status)
    {
        this.status = status;
    }

    public String getDescription()
    {
        return description;
    }

    public void setDescription(String description)
    {
        this.description = description;
    }

    public Long getApplicantId()
    {
        return applicantId;
    }

    public void setApplicantId(Long applicantId)
    {
        this.applicantId = applicantId;
    }

    public Long getHandlerId()
    {
        return handlerId;
    }

    public void setHandlerId(Long handlerId)
    {
        this.handlerId = handlerId;
    }

    public LocalDate getExpectedDate()
    {
        return expectedDate;
    }

    public void setExpectedDate(LocalDate expectedDate)
    {
        this.expectedDate = expectedDate;
    }
}
