package com.ruoyi.system.mapper;

import java.util.Date;
import java.util.List;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Update;
import com.ruoyi.common.core.domain.entity.SysUser;

/**
 * 用户表 数据层
 * 
 * @author ruoyi
 */
public interface SysUserMapper
{
    /**
     * 根据条件分页查询用户列表
     * 
     * @param sysUser 用户信息
     * @return 用户信息集合信息
     */
    public List<SysUser> selectUserList(SysUser sysUser);

    /**
     * 根据条件分页查询已配用户角色列表
     * 
     * @param user 用户信息
     * @return 用户信息集合信息
     */
    public List<SysUser> selectAllocatedList(SysUser user);

    /**
     * 根据条件分页查询未分配用户角色列表
     * 
     * @param user 用户信息
     * @return 用户信息集合信息
     */
    public List<SysUser> selectUnallocatedList(SysUser user);

    /**
     * 通过用户名查询用户
     * 
     * @param employeeId 用户名
     * @return 用户对象信息
     */
    public SysUser selectUserByUserName(String employeeId);

    /**
     * 通过用户ID查询用户
     *
     * @param userId 用户ID
     * @return 用户对象信息
     */
    public SysUser selectUserById(Long userId);

    /**
     * 新增用户信息
     * 
     * @param user 用户信息
     * @return 结果
     */
    public int insertUser(SysUser user);

    /**
     * 修改用户信息
     * 
     * @param user 用户信息
     * @return 结果
     */
    public int updateUser(SysUser user);

    /**
     * 修改用户头像
     * 
     * @param userId 用户ID
     * @param avatar 头像地址
     * @return 结果
     */
    public int updateUserAvatar(@Param("userId") Long userId, @Param("avatar") String avatar);

    /**
     * 修改用户状态
     * 
     * @param userId 用户ID
     * @param status 状态
     * @return 结果
     */
    public int updateUserStatus(@Param("userId") Long userId, @Param("status") String status);

    /**
     * 更新用户登录信息（IP和登录时间）
     * 
     * @param userId 用户ID
     * @param loginIp 登录IP地址
     * @param loginDate 登录时间
     * @return 结果
     */
    public int updateLoginInfo(@Param("userId") Long userId, @Param("loginIp") String loginIp, @Param("loginDate") Date loginDate);

    /**
     * 重置用户密码
     * 
     * @param userId 用户ID
     * @param password 密码
     * @return 结果
     */
    public int resetUserPwd(@Param("userId") Long userId, @Param("password") String password);

    /**
     * 通过用户ID删除用户
     * 
     * @param userId 用户ID
     * @return 结果
     */
    public int deleteUserById(Long userId);

    /**
     * 批量删除用户信息
     * 
     * @param userIds 需要删除的用户ID
     * @return 结果
     */
    public int deleteUserByIds(Long[] userIds);

    /**
     * 校验用户名称是否唯一
     * 
     * @param employeeId 用户名称
     * @return 结果
     */
    public SysUser checkUserNameUnique(String employeeId);

    /**
     * 校验手机号码是否唯一
     *
     * @param phonenumber 手机号码
     * @return 结果
     */
    public SysUser checkPhoneUnique(String phonenumber);

    /**
     * 校验email是否唯一
     *
     * @param email 用户邮箱
     * @return 结果
     */
    public SysUser checkEmailUnique(String email);

    /**
     * 锁住默认工号序列当前行并读取下一个序号（须在新增用户事务内调用）。
     *
     * @return 下一个序号；序列表未初始化时为 null
     */
    @Select("select next_value from sys_employee_sequence where seq_name = 'employee_id' for update")
    public Long selectEmployeeIdNextValue();

    /**
     * 将默认工号序列推进一位。
     *
     * @return 影响行数，正常为 1
     */
    @Update("update sys_employee_sequence set next_value = next_value + 1, update_time = sysdate() where seq_name = 'employee_id'")
    public int incrementEmployeeIdSequence();

    /**
     * 手工指定 Bnnnn 格式工号时，将序列推进到该工号之后，保证后续默认值不撞号。
     *
     * @param nextValue 至少应到达的下一个序号
     * @return 影响行数
     */
    @Update("update sys_employee_sequence set next_value = #{nextValue}, update_time = sysdate() where seq_name = 'employee_id' and next_value < #{nextValue}")
    public int raiseEmployeeIdSequence(@Param("nextValue") long nextValue);

    /**
     * 判断工号是否已被占用（包含逻辑删除的历史人员，不复用工号）。
     *
     * @param employeeId 工号
     * @return 命中行数
     */
    @Select("select count(1) from sys_user where employee_id = #{employeeId}")
    public int countEmployeeId(@Param("employeeId") String employeeId);
}
