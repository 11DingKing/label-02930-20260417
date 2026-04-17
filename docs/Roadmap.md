# 项目路线图 - TCM WebSocket 接口测试

## 项目概述

| 项目 | 内容 |
|-----|------|
| **类型** | Python CLI 测试工具 |
| **目标** | 测试中医智能问诊 WebSocket 流式接口 |
| **交付标准** | Docker 容器化，`docker compose up` 即可运行 |

---

## Phase 1: 基础框架 ✅

- [x] 1.1 需求文档 (`docs/Requirements.md`)
- [x] 1.2 病症测试数据 (`backend/data/symptoms.json`)
- [x] 1.3 核心测试脚本 (`backend/test_tcm_ws.py`)
- [x] 1.4 依赖管理 (`backend/requirements.txt`)
- [x] 1.5 使用说明 (`README.md`)

---

## Phase 2: 容器化部署 ✅

- [x] 2.1 创建 Dockerfile (Python 3.11-slim，支持 ARM64/AMD64)
- [x] 2.2 创建 docker-compose.yml (Mock服务器 + 测试客户端)
- [x] 2.3 Mock WebSocket 服务器 (模拟中医问诊流式返回)
- [x] 2.4 验证 `docker compose up --build` 可正常运行 (15/15 通过)

---

## Phase 3: 项目结构优化 ✅

- [x] 3.1 源代码迁移至 `backend/` 目录
- [x] 3.2 更新 Docker 构建上下文
- [x] 3.3 更新所有相关文档

---

## Phase 4: 功能增强 (可选)

- [ ] 4.1 测试报告 HTML 格式输出
- [ ] 4.2 批量测试并发控制
- [ ] 4.3 自定义病症数据导入

---

## 当前状态

**Phase 1 & Phase 2 & Phase 3 已完成** ✅

测试结果: 15/15 通过，成功率 100%
