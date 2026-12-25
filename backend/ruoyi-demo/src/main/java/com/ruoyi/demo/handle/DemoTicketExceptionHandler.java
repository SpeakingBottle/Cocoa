package com.ruoyi.demo.handle;

import jakarta.validation.ConstraintViolationException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.BindException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import com.ruoyi.common.core.domain.AjaxResult;
import com.ruoyi.demo.exception.DemoTicketException;

/**
 * 仅处理示例模块的已知业务与参数异常；未知异常继续由若依全局处理器兜底。
 */
@Order(Ordered.HIGHEST_PRECEDENCE)
@RestControllerAdvice(basePackages = "com.ruoyi.demo")
public class DemoTicketExceptionHandler
{
    private static final Logger log = LoggerFactory.getLogger(DemoTicketExceptionHandler.class);

    @ExceptionHandler(DemoTicketException.class)
    public AjaxResult handleDemoTicketException(DemoTicketException e)
    {
        log.warn("示例工单业务校验未通过：code={}, message={}", e.getCode(), e.getMessage());
        return AjaxResult.error(e.getCode(), e.getMessage());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public AjaxResult handleMethodArgumentNotValid(MethodArgumentNotValidException e)
    {
        String message = e.getBindingResult().getFieldError() == null
                ? "请求参数不合法"
                : e.getBindingResult().getFieldError().getDefaultMessage();
        return AjaxResult.error(400, message);
    }

    @ExceptionHandler(BindException.class)
    public AjaxResult handleBindException(BindException e)
    {
        String message = e.getAllErrors().isEmpty() ? "请求参数不合法" : e.getAllErrors().get(0).getDefaultMessage();
        return AjaxResult.error(400, message);
    }

    @ExceptionHandler(ConstraintViolationException.class)
    public AjaxResult handleConstraintViolation(ConstraintViolationException e)
    {
        String message = e.getConstraintViolations().isEmpty()
                ? "请求参数不合法"
                : e.getConstraintViolations().iterator().next().getMessage();
        return AjaxResult.error(400, message);
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public AjaxResult handleNotReadable(HttpMessageNotReadableException e)
    {
        log.warn("示例工单请求体格式错误：{}", e.getMessage());
        return AjaxResult.error(400, "请求参数格式不正确，请检查日期与字段格式");
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public AjaxResult handleTypeMismatch(MethodArgumentTypeMismatchException e)
    {
        log.warn("示例工单参数类型错误：{}={}", e.getName(), e.getValue());
        return AjaxResult.error(400, "参数格式不正确：" + e.getName());
    }

    @ExceptionHandler(MissingServletRequestParameterException.class)
    public AjaxResult handleMissingParameter(MissingServletRequestParameterException e)
    {
        return AjaxResult.error(400, "缺少必要参数：" + e.getParameterName());
    }
}
