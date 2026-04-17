# TCM WebSocket 测试工具 Dockerfile
# 多阶段构建，支持 ARM64 (Apple Silicon) 和 AMD64 (x86)

# ==================== 构建阶段 ====================
FROM --platform=$BUILDPLATFORM python:3.11-slim AS builder

WORKDIR /build

# 复制依赖文件
COPY requirements.txt .

# 安装依赖到指定目录
RUN pip install --no-cache-dir --target=/build/deps -r requirements.txt

# ==================== 运行阶段 ====================
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/deps

# 从构建阶段复制依赖
COPY --from=builder /build/deps /app/deps

# 复制项目文件
COPY test_tcm_ws.py .
COPY mock_server.py .
COPY data/ ./data/

# 暴露端口
EXPOSE 8001

# 默认命令：运行测试
CMD ["python", "test_tcm_ws.py"]
