package com.ruoyi.demo.service;

import java.util.List;
import com.ruoyi.demo.domain.dto.DemoTicketActionRequest;
import com.ruoyi.demo.domain.dto.DemoTicketCreateRequest;
import com.ruoyi.demo.domain.dto.DemoTicketQuery;
import com.ruoyi.demo.domain.dto.DemoTicketUpdateRequest;
import com.ruoyi.demo.domain.vo.DemoTicketCreateVo;
import com.ruoyi.demo.domain.vo.DemoTicketDetailVo;
import com.ruoyi.demo.domain.vo.DemoTicketVo;

/**
 * 示例工单业务接口：列表、详情、提交、编辑与四个流转动作。
 */
public interface IDemoTicketService
{
    /** 按服务端数据范围与筛选条件分页查询（分页由控制器交给 PageHelper）。 */
    List<DemoTicketVo> selectTicketList(DemoTicketQuery query);

    /** 查询详情与按 log_id 升序的流转记录；不存在 404，范围外 403。 */
    DemoTicketDetailVo selectTicketDetail(Long ticketId);

    /** 提交工单：生成编号、写入 pending 主表与 submit 日志（同一事务）。 */
    DemoTicketCreateVo submitTicket(DemoTicketCreateRequest request);

    /** 编辑本人待受理工单的标题、优先级、期望日期与描述，不写日志。 */
    void updateTicket(Long ticketId, DemoTicketUpdateRequest request);

    /** 申请人本人或管理员取消待受理工单。 */
    void cancelTicket(Long ticketId, DemoTicketActionRequest request);

    /** 处理人或管理员受理待受理工单，受理人记为当前操作人。 */
    void acceptTicket(Long ticketId);

    /** 示例主管或管理员驳回待受理工单，原因必填。 */
    void rejectTicket(Long ticketId, DemoTicketActionRequest request);

    /** 受理人本人或管理员（代办）完成处理中的工单。 */
    void completeTicket(Long ticketId, DemoTicketActionRequest request);
}
