package com.ruoyi.demo.service;

/**
 * 示例工单数据范围。只由服务端依据登录用户角色计算，不接受前端传入。
 */
public enum DemoTicketScope
{
    /** 全部工单（超级管理员、示例主管）。 */
    ALL,
    /** 公共待受理池 + 当前处理人受理的工单（示例处理人）。 */
    HANDLER,
    /** 仅本人提交的工单（示例申请人）。 */
    REQUESTER,
    /** 未匹配任何示例范围，始终返回空集。 */
    NONE
}
