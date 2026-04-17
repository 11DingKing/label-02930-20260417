# 需求文档 - TCM WebSocket 接口测试

## 项目概述

测试中医智能问诊 WebSocket 流式接口，验证接口连通性和返回数据格式。

## 接口信息

| 项目 | 内容 |
|-----|------|
| **URL** | `wss://115.190.226.72:8001/a/agent/interaction/streaming` |
| **协议** | WebSocket (WS/WSS) |
| **模式** | 流式返回 |
| **agent_code** | `tcm` (固定为中医问诊模式) |

## 连接参数

| 参数 | 类型 | 说明 |
|-----|------|------|
| `conversation_id` | string | 会话ID |
| `user_id` | string | 用户ID (需与创建会话一致) |
| `tcm_roughly_rounds` | int | 粗略问诊轮数，默认2 |
| `tcm_detail_rounds` | int | 精细问诊轮数，默认3 |

## 发送格式

```json
{
  "user_message": "用户消息/病症描述"
}
```

## 返回格式

```json
{
  "code": 0,
  "message": "",
  "voice_id": "uuid",
  "data": {
    "status": "streaming|DONE",
    "thinking": "",
    "answer": "流式文本片段",
    "agent_code": "tcm"
  }
}
```

## 状态说明

- `status: "streaming"` - 流式传输中
- `status: "DONE"` - 流式传输完成

## 测试目标

1. 验证 WebSocket 连接建立
2. 发送病症描述消息
3. 接收并解析流式返回
4. 拼接完整回复内容
5. 正确识别传输结束标识
