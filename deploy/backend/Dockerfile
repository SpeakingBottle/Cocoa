# syntax=docker/dockerfile:1.7
# ---------------------------------------------------------------------------
# 慕斯后端镜像：从源码构建 Spring Boot 多模块工程，以非 root 用户运行。
# 构建上下文为仓库根目录（见 deploy/docker-compose.yml）。
# ---------------------------------------------------------------------------
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /workspace

# 先复制 POM 以复用依赖下载缓存；源码变动时不必重新解析全部依赖。
COPY backend/pom.xml ./pom.xml
COPY backend/ruoyi-admin/pom.xml ./ruoyi-admin/pom.xml
COPY backend/ruoyi-common/pom.xml ./ruoyi-common/pom.xml
COPY backend/ruoyi-framework/pom.xml ./ruoyi-framework/pom.xml
COPY backend/ruoyi-quartz/pom.xml ./ruoyi-quartz/pom.xml
COPY backend/ruoyi-system/pom.xml ./ruoyi-system/pom.xml
COPY backend/ruoyi-demo/pom.xml ./ruoyi-demo/pom.xml

COPY backend/ ./
RUN mvn -B -ntp -DskipTests package

FROM eclipse-temurin:17-jre-jammy AS runtime

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system mousse \
    && useradd --system --gid mousse --home-dir /home/mousse --shell /usr/sbin/nologin mousse \
    && mkdir -p /app/config /home/mousse/logs /home/mousse/uploadPath \
    && chown -R mousse:mousse /app /home/mousse

WORKDIR /app
COPY --from=build --chown=mousse:mousse /workspace/ruoyi-admin/target/ruoyi-admin.jar /app/app.jar

ENV JAVA_OPTS="-Xms256m -Xmx512m" \
    MOUSSE_UPLOAD_PATH=/home/mousse/uploadPath \
    LOG_PATH=/home/mousse/logs

USER mousse
EXPOSE 8080

# 外置配置由 Compose 只读挂载到 /app/config/application.yml；文件可选，缺失时使用打包配置。
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar /app/app.jar --spring.config.additional-location=optional:file:/app/config/application.yml"]
