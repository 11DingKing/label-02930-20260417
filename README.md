# TCM WebSocket 流式接口测试

中医智能问诊 WebSocket 流式接口测试工具。

## 1. How to Run

```bash
docker compose up --build -d
```

查看测试日志：

```bash
docker compose logs -f
```

## 2. Services

| 服务 | 地址 | 说明 |
|-----|------|------|
| Mock Server | ws://localhost:8001 | WebSocket Mock 服务器 |
| Tester | - | 自动运行测试并退出 |

测试结果保存至 `backend/data/test_results.json`

## 3. 测试账号

本项目为接口测试工具，无需登录账号。

连接参数自动生成：
- `user_id`: UUID 自动生成
- `conversation_id`: UUID 自动生成

可通过命令行指定：

```bash
cd backend
python test_tcm_ws.py --user-id your_user_id --conversation-id your_conv_id
```

## 4. 题目内容

```
desc: 智能交互(ws)(流式) 

url: ws(s)://115.190.226.72:8001/a/agent/interaction/streaming 

method: WS/WSS 

<connect>: 
conversation_id: 会话id 
user_id: 用户id 
tcm_roughly_rounds: 粗略问诊轮数，默认2轮 
tcm_detail_rounds: 精细问诊轮数，默认3轮 

<send>: 
{ 
user_message: 用户消息 
} 

return:json数据结构:
- code: 状态编号 0(成功)/非0(失败) 
- message: 错误信息 
- voice_id: 此连接唯一标识 
- data.status: 流式状态 streaming(流式中)/DONE(完成) 
- data.thinking: 思考内容 
- data.answer: 数字人话术 
- data.agent_code: 智能体编码 chat/tcm/health/pulse/function/knowledge

要求：使用python代码测试接口，agent_code固定为tcm
```

---

## 项目简介

本项目实现了中医智能问诊 WebSocket 流式接口的自动化测试，包含：

- **测试客户端** (`backend/test_tcm_ws.py`): WebSocket 连接、消息发送、流式响应解析
- **Mock 服务器** (`backend/mock_server.py`): 模拟真实接口返回流式中医诊断建议
- **病症数据集** (`backend/data/symptoms.json`): 15条常见中医证型描述

## 技术栈

| 类别 | 技术 |
|-----|------|
| 语言 | Python 3.11 |
| WebSocket | websockets 12.0 |
| 容器化 | Docker, Docker Compose |
| 数据格式 | JSON |

## 项目结构

```
├── docker-compose.yml       # 容器编排配置
├── backend/                 # 后端源代码
│   ├── Dockerfile           # 容器构建文件
│   ├── requirements.txt     # Python 依赖
│   ├── test_tcm_ws.py       # WebSocket 测试客户端
│   ├── mock_server.py       # Mock 服务器
│   └── data/
│       ├── symptoms.json    # 15条病症测试数据
│       └── test_results.json # 测试结果（运行后生成）
└── docs/
    ├── Requirements.md      # 需求文档
    ├── Roadmap.md           # 项目路线图
    ├── AuditReport.md       # 审计报告
    └── SelfTestReport.md    # 自测报告
```

## 本地开发

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 运行所有测试
python test_tcm_ws.py

# 测试前3条
python test_tcm_ws.py -n 3

# 交互式测试
python test_tcm_ws.py --interactive

# 指定接口地址
python test_tcm_ws.py --ws-url ws://115.190.226.72:8001/a/agent/interaction/streaming
```

## 切换到真实服务器

修改 `backend/test_tcm_ws.py` 中的 `WS_URL`：

```python
WS_URL = "ws://115.190.226.72:8001/a/agent/interaction/streaming"
```

或通过命令行参数：

```bash
python test_tcm_ws.py --ws-url ws://115.190.226.72:8001/a/agent/interaction/streaming
```

## 测试数据

| ID | 证型 | 症状描述 |
|----|------|---------|
| 1 | 感冒风寒 | 怕冷、流清鼻涕、头痛、全身酸痛 |
| 2 | 感冒风热 | 发烧、喉咙痛、咳嗽有黄痰、口干 |
| 3 | 脾胃虚弱 | 没胃口、腹胀、大便稀溏、面色发黄 |
| 4 | 肝气郁结 | 烦躁、胸闷、两肋胀痛、失眠 |
| 5 | 肾阳虚 | 腰膝酸软、怕冷、手脚冰凉、夜尿多 |
| 6 | 肾阴虚 | 头晕耳鸣、失眠多梦、盗汗 |
| 7-15 | ... | 气血两虚、湿热内蕴、痰湿体质等 |
