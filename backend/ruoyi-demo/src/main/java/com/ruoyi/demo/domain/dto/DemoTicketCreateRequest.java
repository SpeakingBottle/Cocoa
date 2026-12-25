package com.ruoyi.demo.domain.dto;

import java.time.LocalDate;
import com.fasterxml.jackson.annotation.JsonFormat;
import jakarta.validation.constraints.NotBlank;

/**
 * 提交工单请求。申请人、编号、状态、时间均由服务端生成，不在请求 DTO 中暴露。
 */
public class DemoTicketCreateRequest
{
    @NotBlank(message = "工单标题不能为空")
    private String title;

    @NotBlank(message = "工单类型不能为空")
    private String ticketType;

    @NotBlank(message = "优先级不能为空")
    private String priority;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate expectedDate;

    @NotBlank(message = "问题描述不能为空")
    private String description;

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

    public LocalDate getExpectedDate()
    {
        return expectedDate;
    }

    public void setExpectedDate(LocalDate expectedDate)
    {
        this.expectedDate = expectedDate;
    }

    public String getDescription()
    {
        return description;
    }

    public void setDescription(String description)
    {
        this.description = description;
    }
}
