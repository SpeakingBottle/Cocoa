package com.ruoyi.demo.exception;

/**
 * 示例工单业务异常：携带对前端有意义的业务码（400/403/404/409/500）。
 */
public class DemoTicketException extends RuntimeException
{
    private static final long serialVersionUID = 1L;

    private final int code;

    public DemoTicketException(int code, String message)
    {
        super(message);
        this.code = code;
    }

    public int getCode()
    {
        return code;
    }
}
