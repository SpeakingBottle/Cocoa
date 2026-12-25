package com.ruoyi.demo.domain.dto;

import java.time.LocalDate;
import com.fasterxml.jackson.annotation.JsonFormat;
import jakarta.validation.constraints.NotBlank;

/**
 * 编辑待受理工单请求。工单类型提交后不可修改，因此本 DTO 不含 ticketType。
 */
public class DemoTicketUpdateRequest
{
    @NotBlank(message = "工单标题不能为空")
    private String title;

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
