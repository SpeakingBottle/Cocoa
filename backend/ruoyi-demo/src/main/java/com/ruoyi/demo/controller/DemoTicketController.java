package com.ruoyi.demo.controller;

import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import com.ruoyi.common.utils.MousseSortUtils;
import com.ruoyi.common.core.controller.BaseController;
import com.ruoyi.common.core.domain.AjaxResult;
import com.ruoyi.common.core.page.TableDataInfo;
import com.ruoyi.demo.domain.dto.DemoTicketActionRequest;
import com.ruoyi.demo.domain.dto.DemoTicketCreateRequest;
import com.ruoyi.demo.domain.dto.DemoTicketQuery;
import com.ruoyi.demo.domain.dto.DemoTicketUpdateRequest;
import com.ruoyi.demo.domain.vo.DemoTicketCreateVo;
import com.ruoyi.demo.domain.vo.DemoTicketDetailVo;
import com.ruoyi.demo.domain.vo.DemoTicketVo;
import com.ruoyi.demo.service.IDemoTicketService;

/**
 * 示例工单接口。权限标识与 doc/system-design/04-permission-matrix.csv 一一对应。
 */
@Validated
@RestController
@RequestMapping("/demo/ticket")
public class DemoTicketController extends BaseController
{
    @Autowired
    private IDemoTicketService demoTicketService;

    /**
     * 工单列表与筛选：先由服务端附加数据范围，再分页返回范围内筛选总数。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:list')")
    @GetMapping("/list")
    public TableDataInfo list(@Validated DemoTicketQuery query)
    {
        MousseSortUtils.startPage(Map.of(
                "expectedDate", "t.expected_date",
                "createTime", "t.create_time",
                "applicantName", MousseSortUtils.pinyin("concat(ifnull(u.nick_name, ''), ifnull(u.employee_id, ''))"),
                "handlerName", MousseSortUtils.pinyin("concat(ifnull(h.nick_name, ''), ifnull(h.employee_id, ''))")));
        try
        {
            List<DemoTicketVo> list = demoTicketService.selectTicketList(query);
            return getDataTable(list);
        }
        finally
        {
            clearPage();
        }
    }

    /**
     * 工单详情与流转记录。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:query')")
    @GetMapping("/{ticketId}")
    public AjaxResult detail(@PathVariable("ticketId") Long ticketId)
    {
        DemoTicketDetailVo detail = demoTicketService.selectTicketDetail(ticketId);
        return success(detail);
    }

    /**
     * 提交新工单，返回主键与业务编号。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:add')")
    @PostMapping
    public AjaxResult submit(@Validated @RequestBody DemoTicketCreateRequest request)
    {
        DemoTicketCreateVo created = demoTicketService.submitTicket(request);
        return AjaxResult.success("提交成功", created);
    }

    /**
     * 编辑本人待受理工单（请求体不含 ticketType）。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:edit')")
    @PutMapping("/{ticketId}")
    public AjaxResult edit(@PathVariable("ticketId") Long ticketId,
            @Validated @RequestBody DemoTicketUpdateRequest request)
    {
        demoTicketService.updateTicket(ticketId, request);
        return success("修改成功");
    }

    /**
     * 取消待受理工单；remark 选填。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:cancel')")
    @PostMapping("/{ticketId}/cancel")
    public AjaxResult cancel(@PathVariable("ticketId") Long ticketId,
            @RequestBody(required = false) DemoTicketActionRequest request)
    {
        demoTicketService.cancelTicket(ticketId, request);
        return success("已取消");
    }

    /**
     * 受理待受理工单；无请求体。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:accept')")
    @PostMapping("/{ticketId}/accept")
    public AjaxResult accept(@PathVariable("ticketId") Long ticketId)
    {
        demoTicketService.acceptTicket(ticketId);
        return success("已受理");
    }

    /**
     * 驳回待受理工单；remark 必填，1-500 字符。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:reject')")
    @PostMapping("/{ticketId}/reject")
    public AjaxResult reject(@PathVariable("ticketId") Long ticketId,
            @RequestBody(required = false) DemoTicketActionRequest request)
    {
        demoTicketService.rejectTicket(ticketId, request);
        return success("已驳回");
    }

    /**
     * 完成处理中的工单；remark 选填，0-500 字符。
     */
    @PreAuthorize("@ss.hasPermi('demo:ticket:complete')")
    @PostMapping("/{ticketId}/complete")
    public AjaxResult complete(@PathVariable("ticketId") Long ticketId,
            @RequestBody(required = false) DemoTicketActionRequest request)
    {
        demoTicketService.completeTicket(ticketId, request);
        return success("已完成");
    }
}
