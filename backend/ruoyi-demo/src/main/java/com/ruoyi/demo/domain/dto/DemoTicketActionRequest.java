package com.ruoyi.demo.domain.dto;

/**
 * 流转动作备注请求：取消/完成选填，驳回必填（由服务层按动作校验并去除首尾空白）。
 */
public class DemoTicketActionRequest
{
    private String remark;

    public String getRemark()
    {
        return remark;
    }

    public void setRemark(String remark)
    {
        this.remark = remark;
    }
}
