package com.ruoyi.framework.config;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;
import org.springframework.web.filter.CorsFilter;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;
import com.ruoyi.common.config.RuoYiConfig;
import com.ruoyi.common.constant.Constants;
import com.ruoyi.common.utils.StringUtils;
import com.ruoyi.framework.interceptor.RepeatSubmitInterceptor;

/**
 * 通用配置
 * 
 * @author ruoyi
 */
@Configuration
public class ResourcesConfig implements WebMvcConfigurer
{
    @Autowired
    private RepeatSubmitInterceptor repeatSubmitInterceptor;

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry)
    {
        /** 本地文件上传路径 */
        registry.addResourceHandler(Constants.RESOURCE_PREFIX + "/**")
                .addResourceLocations("file:" + RuoYiConfig.getProfile() + "/");
    }

    /**
     * 自定义拦截规则
     */
    @Override
    public void addInterceptors(InterceptorRegistry registry)
    {
        registry.addInterceptor(repeatSubmitInterceptor).addPathPatterns("/**");
    }

    /**
     * 跨域配置。
     * ⚠️ 跨域收口：原实现 AllowedOriginPattern("*") 全放行（未开 allowCredentials，
     * 匿名端点可被任意站点跨域调用）。本项目生产为 nginx 同源部署（前端静态 + /prod-api 反代同域）、
     * 本地开发 vite 亦走 proxy——浏览器跨域场景实际不存在，通配符纯属多余攻击面。
     * 现改为白名单配置驱动：ruoyi.cors.allowed-origin-patterns 逗号分隔；未配置（默认）不注册任何
     * 来源模式，即除同源外一律拒绝跨域。若未来前端拆独立域名，在部署外部配置中显式列入该域名即可。
     */
    @Value("${ruoyi.cors.allowed-origin-patterns:}")
    private String allowedOriginPatterns;

    @Bean
    public CorsFilter corsFilter()
    {
        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        if (StringUtils.isNotBlank(allowedOriginPatterns))
        {
            CorsConfiguration config = new CorsConfiguration();
            // 设置访问源地址——仅接受显式配置的来源模式
            for (String pattern : allowedOriginPatterns.split(","))
            {
                if (StringUtils.isNotBlank(pattern))
                {
                    config.addAllowedOriginPattern(pattern.trim());
                }
            }
            // 设置访问源请求头
            config.addAllowedHeader("*");
            // 设置访问源请求方法
            config.addAllowedMethod("*");
            // 有效期 1800秒
            config.setMaxAge(1800L);
            source.registerCorsConfiguration("/**", config);
        }
        // ⚠️ 未配置任何来源时【不注册映射】而非注册空配置：
        // 空配置仍命中 /** 会把浏览器同源 POST（Chrome 等会带 Origin 头）一并判为非法跨域 403；
        // 不注册则 getCorsConfiguration 返回 null → DefaultCorsProcessor 直接放行（不发跨域响应头，
        // 第三方站点依旧读不到响应）。本部署同源，默认即该分支。
        return new CorsFilter(source);
    }
}