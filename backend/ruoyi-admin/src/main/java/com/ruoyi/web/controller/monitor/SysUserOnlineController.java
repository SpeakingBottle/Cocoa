package com.ruoyi.web.controller.monitor;

import java.text.Collator;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import com.ruoyi.common.annotation.Log;
import com.ruoyi.common.constant.CacheConstants;
import com.ruoyi.common.core.controller.BaseController;
import com.ruoyi.common.core.domain.AjaxResult;
import com.ruoyi.common.core.domain.model.LoginUser;
import com.ruoyi.common.core.page.PageDomain;
import com.ruoyi.common.core.page.TableDataInfo;
import com.ruoyi.common.core.page.TableSupport;
import com.ruoyi.common.core.redis.RedisCache;
import com.ruoyi.common.enums.BusinessType;
import com.ruoyi.common.utils.StringUtils;
import com.ruoyi.system.domain.SysUserOnline;
import com.ruoyi.system.service.ISysUserOnlineService;

/**
 * 在线用户监控
 * 
 * @author ruoyi
 */
@RestController
@RequestMapping("/monitor/online")
public class SysUserOnlineController extends BaseController
{
    @Autowired
    private ISysUserOnlineService userOnlineService;

    @Autowired
    private RedisCache redisCache;

    @PreAuthorize("@ss.hasPermi('monitor:online:list')")
    @GetMapping("/list")
    public TableDataInfo list(String ipaddr, String employeeId)
    {
        Collection<String> keys = redisCache.keys(CacheConstants.LOGIN_TOKEN_KEY + "*");
        List<SysUserOnline> userOnlineList = new ArrayList<SysUserOnline>();
        for (String key : keys)
        {
            LoginUser user = redisCache.getCacheObject(key);
            if (StringUtils.isNotEmpty(ipaddr) && StringUtils.isNotEmpty(employeeId))
            {
                userOnlineList.add(userOnlineService.selectOnlineByInfo(ipaddr, employeeId, user));
            }
            else if (StringUtils.isNotEmpty(ipaddr))
            {
                userOnlineList.add(userOnlineService.selectOnlineByIpaddr(ipaddr, user));
            }
            else if (StringUtils.isNotEmpty(employeeId) && StringUtils.isNotNull(user.getUser()))
            {
                userOnlineList.add(userOnlineService.selectOnlineByUserName(employeeId, user));
            }
            else
            {
                userOnlineList.add(userOnlineService.loginUserToUserOnline(user));
            }
        }
        Collections.reverse(userOnlineList);
        userOnlineList.removeAll(Collections.singleton(null));
        sortOnlineList(userOnlineList);
        return getDataTable(userOnlineList);
    }

    /**
     * 在线会话来自 Redis、不走 SQL 分页：仅对白名单内的人员列与登录时间排序。
     * 人员展示名按中文拼音排序，其他列或未知列保持原有逆序时间顺序。
     */
    private void sortOnlineList(List<SysUserOnline> list)
    {
        PageDomain pageDomain = TableSupport.buildPageRequest();
        String column = pageDomain.getOrderByColumn();
        boolean desc = "desc".equalsIgnoreCase(pageDomain.getIsAsc());
        Comparator<SysUserOnline> comparator = null;
        if ("displayName".equals(column))
        {
            Collator chinese = Collator.getInstance(Locale.CHINA);
            comparator = (left, right) -> chinese.compare(
                    left.getDisplayName() == null ? "" : left.getDisplayName(),
                    right.getDisplayName() == null ? "" : right.getDisplayName());
        }
        else if ("loginTime".equals(column))
        {
            comparator = Comparator.comparing(SysUserOnline::getLoginTime, Comparator.nullsLast(Comparator.naturalOrder()));
        }
        if (comparator == null)
        {
            return;
        }
        if (desc)
        {
            comparator = comparator.reversed();
        }
        comparator = comparator.thenComparing(SysUserOnline::getTokenId, Comparator.nullsLast(Comparator.naturalOrder()));
        list.sort(comparator);
    }

    /**
     * 强退用户
     */
    @PreAuthorize("@ss.hasPermi('monitor:online:forceLogout')")
    @Log(title = "在线用户", businessType = BusinessType.FORCE)
    @DeleteMapping("/{tokenId}")
    public AjaxResult forceLogout(@PathVariable String tokenId)
    {
        redisCache.deleteObject(CacheConstants.LOGIN_TOKEN_KEY + tokenId);
        return success();
    }
}
