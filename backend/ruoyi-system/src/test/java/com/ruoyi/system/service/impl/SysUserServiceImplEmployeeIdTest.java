package com.ruoyi.system.service.impl;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.inOrder;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InOrder;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import com.ruoyi.common.core.domain.entity.SysUser;
import com.ruoyi.common.exception.ServiceException;
import com.ruoyi.system.mapper.SysUserMapper;
import java.util.List;

/**
 * 原生用户新增的默认工号分配单测（Mockito）。
 *
 * 只验证服务层编排：空工号如何按序列取号、遇到历史占用如何跳过、显式 Bnnnn 工号如何推进序列。
 * 数据库行锁与唯一约束的真实并发行为不由本测试证明，仍需专用 MySQL 实例回归。
 */
@ExtendWith(MockitoExtension.class)
class SysUserServiceImplEmployeeIdTest
{
    @Mock
    private SysUserMapper userMapper;

    @InjectMocks
    private SysUserServiceImpl userService;

    private SysUser newUser(String employeeId)
    {
        SysUser user = new SysUser();
        user.setEmployeeId(employeeId);
        user.setNickName("工号测试");
        return user;
    }

    private void stubInsertAssignsId()
    {
        when(userMapper.insertUser(any(SysUser.class))).thenAnswer(invocation -> {
            SysUser inserted = invocation.getArgument(0);
            inserted.setUserId(100L);
            return 1;
        });
    }

    @Test
    void blankEmployeeIdTakesNextSequenceValueAndInsertsTheAssignedNumber()
    {
        stubInsertAssignsId();
        when(userMapper.selectEmployeeIdNextValue()).thenReturn(5L);
        when(userMapper.incrementEmployeeIdSequence()).thenReturn(1);
        when(userMapper.countEmployeeId("B0005")).thenReturn(0);
        SysUser user = newUser("   ");

        assertEquals(1, userService.insertUser(user));
        assertEquals("B0005", user.getEmployeeId());

        InOrder order = inOrder(userMapper);
        order.verify(userMapper).selectEmployeeIdNextValue();
        order.verify(userMapper).incrementEmployeeIdSequence();
        order.verify(userMapper).countEmployeeId("B0005");
        order.verify(userMapper).insertUser(user);
        verify(userMapper, never()).raiseEmployeeIdSequence(anyLong());
    }

    @Test
    void autoAssignmentSkipsIdsAlreadyOccupiedByExistingOrDeletedUsers()
    {
        stubInsertAssignsId();
        when(userMapper.selectEmployeeIdNextValue()).thenReturn(5L);
        when(userMapper.incrementEmployeeIdSequence()).thenReturn(1);
        when(userMapper.countEmployeeId("B0005")).thenReturn(1);
        when(userMapper.countEmployeeId("B0006")).thenReturn(0);
        SysUser user = newUser(null);

        assertEquals(1, userService.insertUser(user));
        assertEquals("B0006", user.getEmployeeId());
        verify(userMapper, times(2)).incrementEmployeeIdSequence();
        verify(userMapper).countEmployeeId("B0005");
        verify(userMapper).countEmployeeId("B0006");
        verify(userMapper, never()).raiseEmployeeIdSequence(anyLong());
        verify(userMapper).insertUser(user);
    }

    @Test
    void explicitDefaultFormatEmployeeIdIsTrimmedAndPushesSequencePastIt()
    {
        stubInsertAssignsId();
        SysUser user = newUser("  B0042  ");

        assertEquals(1, userService.insertUser(user));
        assertEquals("B0042", user.getEmployeeId());
        verify(userMapper).raiseEmployeeIdSequence(43L);
        verify(userMapper, never()).selectEmployeeIdNextValue();
        verify(userMapper, never()).incrementEmployeeIdSequence();
        verify(userMapper, never()).countEmployeeId(anyString());
        verify(userMapper).insertUser(user);
    }

    @Test
    void explicitCustomEmployeeIdDoesNotConsumeOrAdvanceDefaultSequence()
    {
        stubInsertAssignsId();
        SysUser user = newUser(" qa_zhang ");

        assertEquals(1, userService.insertUser(user));
        assertEquals("qa_zhang", user.getEmployeeId());
        verify(userMapper, never()).selectEmployeeIdNextValue();
        verify(userMapper, never()).incrementEmployeeIdSequence();
        verify(userMapper, never()).raiseEmployeeIdSequence(anyLong());
        verify(userMapper, never()).countEmployeeId(anyString());
        verify(userMapper).insertUser(user);
    }

    @Test
    void uninitializedSequenceRejectsCreationBeforeAnyWrite()
    {
        when(userMapper.selectEmployeeIdNextValue()).thenReturn(null);
        SysUser user = newUser("");

        ServiceException error = assertThrows(ServiceException.class, () -> userService.insertUser(user));
        assertEquals("默认工号序列未初始化，请联系管理员", error.getMessage());
        verify(userMapper, never()).incrementEmployeeIdSequence();
        verify(userMapper, never()).insertUser(any(SysUser.class));
    }

    @Test
    void failedSequenceIncrementRejectsCreationBeforeInsert()
    {
        when(userMapper.selectEmployeeIdNextValue()).thenReturn(5L);
        when(userMapper.incrementEmployeeIdSequence()).thenReturn(0);
        SysUser user = newUser("");

        ServiceException error = assertThrows(ServiceException.class, () -> userService.insertUser(user));
        assertEquals("默认工号序列推进失败，请联系管理员", error.getMessage());
        verify(userMapper, never()).countEmployeeId(anyString());
        verify(userMapper, never()).insertUser(any(SysUser.class));
    }

    @Test
    void selfRegistrationWithExplicitDefaultEmployeeIdTrimsAndAdvancesSequence()
    {
        SysUser user = newUser("  B0042 ");
        when(userMapper.insertUser(user)).thenReturn(1);

        assertTrue(userService.registerUser(user));
        assertEquals("B0042", user.getEmployeeId());
        verify(userMapper).raiseEmployeeIdSequence(43L);
        verify(userMapper, never()).selectEmployeeIdNextValue();
        verify(userMapper, never()).incrementEmployeeIdSequence();
    }

    @Test
    void selfRegistrationWithCustomEmployeeIdDoesNotTouchDefaultSequence()
    {
        SysUser user = newUser(" qa_zhang ");
        when(userMapper.insertUser(user)).thenReturn(1);

        assertTrue(userService.registerUser(user));
        assertEquals("qa_zhang", user.getEmployeeId());
        verify(userMapper, never()).raiseEmployeeIdSequence(anyLong());
        verify(userMapper, never()).incrementEmployeeIdSequence();
    }

    @Test
    void importRejectsEmployeeIdOccupiedByActiveUser()
    {
        when(userMapper.countEmployeeId("B0002")).thenReturn(1);
        when(userMapper.selectUserByUserName("B0002")).thenReturn(newUser("B0002"));
        SysUser imported = newUser(" B0002 ");
        imported.setNickName("导入测试");

        ServiceException error = assertThrows(ServiceException.class,
                () -> userService.importUser(List.of(imported), false, "B0001"));
        assertTrue(error.getMessage().contains("工号 B0002 已存在"));
        verify(userMapper, never()).insertUser(any(SysUser.class));
    }

    @Test
    void importRejectsEmployeeIdOccupiedByLogicallyDeletedUser()
    {
        when(userMapper.countEmployeeId("B0002")).thenReturn(1);
        when(userMapper.selectUserByUserName("B0002")).thenReturn(null);
        SysUser imported = newUser("B0002");
        imported.setNickName("导入测试");

        ServiceException error = assertThrows(ServiceException.class,
                () -> userService.importUser(List.of(imported), true, "B0001"));
        assertTrue(error.getMessage().contains("已被历史人员占用，不可复用"));
        verify(userMapper, never()).updateUser(any(SysUser.class));
        verify(userMapper, never()).insertUser(any(SysUser.class));
    }
}
