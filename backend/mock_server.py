#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TCM WebSocket Mock 服务器
模拟中医智能问诊 WebSocket 流式接口
"""

import asyncio
import json
import uuid
import random
from datetime import datetime

try:
    import websockets
except ImportError:
    print("❌ 请先安装 websockets: pip install websockets")
    exit(1)


# Mock 服务器配置
HOST = "0.0.0.0"
PORT = 8001

# 模拟中医诊断回复
TCM_RESPONSES = {
    "风寒": [
        "根据您的描述，您出现怕冷、流清鼻涕、头痛、全身酸痛等症状，",
        "这是典型的风寒感冒表现。",
        "中医认为这是外感风寒之邪，卫阳被遏所致。",
        "建议您可以服用风寒感冒颗粒或葱姜红糖水发汗解表，",
        "注意保暖，多休息，忌食生冷。",
        "如果症状加重或持续不退，建议及时就医。"
    ],
    "风热": [
        "根据您描述的发热、喉咙痛、咳嗽有黄痰、口干等症状，",
        "这符合风热感冒的典型表现。",
        "中医辨证为风热犯表，肺气失宣。",
        "建议服用银翘散或板蓝根颗粒清热解表，",
        "多喝温水，饮食清淡，忌辛辣油腻。",
        "若高热不退或咳嗽加重，请及时就医检查。"
    ],
    "脾胃": [
        "您描述的食欲不振、腹胀、大便稀溏、面色发黄、容易疲劳等症状，",
        "属于中医脾胃虚弱的范畴。",
        "脾主运化，脾虚则运化无力，水湿内停。",
        "建议您可以服用香砂六君子丸或参苓白术散健脾益气，",
        "饮食宜温软易消化，少食生冷油腻，",
        "可适当食用山药、莲子、大枣等健脾食物。"
    ],
    "肝气": [
        "您描述的心情烦躁、胸闷、两肋胀痛、失眠等症状，",
        "中医辨证为肝气郁结。",
        "肝主疏泄，情志不遂则肝气郁滞。",
        "建议服用逍遥丸或柴胡疏肝散疏肝理气，",
        "注意调节情绪，保持心情舒畅，",
        "可做适当运动如散步、太极拳等。"
    ],
    "肾阳": [
        "您描述的腰膝酸软、怕冷、手脚冰凉、夜尿多等症状，",
        "这是肾阳虚的典型表现。",
        "肾为先天之本，肾阳虚则温煦失职。",
        "建议服用金匮肾气丸或右归丸温补肾阳，",
        "饮食可多食羊肉、核桃、韭菜等温阳食物，",
        "避免过度劳累，注意腰部保暖。"
    ],
    "肾阴": [
        "您描述的腰膝酸软、头晕耳鸣、失眠多梦、盗汗等症状，",
        "属于中医肾阴虚的范畴。",
        "肾阴不足，虚火内生，故见诸证。",
        "建议服用六味地黄丸或左归丸滋补肾阴，",
        "饮食宜清淡，可食用黑芝麻、枸杞、桑葚等滋阴食物，",
        "保持充足睡眠，避免熬夜。"
    ],
    "default": [
        "感谢您的描述，我正在为您分析症状。",
        "根据中医理论，您的症状需要综合辨证。",
        "建议您保持良好的生活作息，",
        "饮食有节，起居有常。",
        "如症状持续或加重，建议前往正规中医院就诊，",
        "由专业中医师为您进行望闻问切，制定个性化调理方案。"
    ]
}


def get_tcm_response(message: str) -> list:
    """根据用户消息选择对应的中医回复"""
    message_lower = message.lower()
    
    if "风寒" in message or ("怕冷" in message and "清鼻涕" in message):
        return TCM_RESPONSES["风寒"]
    elif "风热" in message or ("发烧" in message and "喉咙痛" in message):
        return TCM_RESPONSES["风热"]
    elif "脾胃" in message or "没胃口" in message or "腹胀" in message:
        return TCM_RESPONSES["脾胃"]
    elif "肝气" in message or "烦躁" in message or "胸闷" in message:
        return TCM_RESPONSES["肝气"]
    elif "肾阳" in message or ("怕冷" in message and "夜尿" in message):
        return TCM_RESPONSES["肾阳"]
    elif "肾阴" in message or "盗汗" in message or "头晕耳鸣" in message:
        return TCM_RESPONSES["肾阴"]
    else:
        return TCM_RESPONSES["default"]


async def handle_connection(websocket):
    """处理 WebSocket 连接"""
    
    # 解析连接参数 (新版 websockets 通过 websocket.path 获取路径)
    from urllib.parse import urlparse, parse_qs
    path = websocket.path if hasattr(websocket, 'path') else "/"
    parsed = urlparse(path)
    params = parse_qs(parsed.query)
    
    conversation_id = params.get("conversation_id", ["unknown"])[0]
    user_id = params.get("user_id", ["unknown"])[0]
    
    print(f"\n{'='*50}")
    print(f"📥 新连接建立")
    print(f"   会话ID: {conversation_id}")
    print(f"   用户ID: {user_id}")
    print(f"   时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")
    
    voice_id = str(uuid.uuid4())
    
    try:
        async for message in websocket:
            print(f"\n📨 收到消息: {message}")
            
            try:
                data = json.loads(message)
                user_message = data.get("user_message", "")
            except json.JSONDecodeError:
                user_message = message
            
            print(f"   用户消息: {user_message}")
            
            # 获取对应的中医回复
            response_parts = get_tcm_response(user_message)
            
            print(f"\n📤 开始流式返回 ({len(response_parts)} 个片段)")
            
            # 流式返回每个片段
            for i, part in enumerate(response_parts):
                # 将每个片段再拆分成更小的单位（模拟真实流式效果）
                for char_chunk in [part[j:j+3] for j in range(0, len(part), 3)]:
                    response = {
                        "code": 0,
                        "message": "",
                        "voice_id": voice_id,
                        "data": {
                            "status": "streaming",
                            "thinking": "",
                            "answer": char_chunk,
                            "agent_code": "tcm"
                        }
                    }
                    await websocket.send(json.dumps(response, ensure_ascii=False))
                    await asyncio.sleep(0.05)  # 模拟流式延迟
            
            # 发送结束标识
            done_response = {
                "code": 0,
                "message": "",
                "voice_id": voice_id,
                "data": {
                    "status": "DONE",
                    "thinking": "",
                    "answer": "",
                    "agent_code": "tcm"
                }
            }
            await websocket.send(json.dumps(done_response, ensure_ascii=False))
            print(f"✅ 流式返回完成")
            
    except websockets.exceptions.ConnectionClosed:
        print(f"🔌 连接关闭: {conversation_id}")


async def main():
    """启动 Mock 服务器"""
    
    print("\n" + "█" * 60)
    print("  🏥 TCM WebSocket Mock 服务器")
    print(f"  📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("█" * 60)
    print(f"\n✅ Startup Success")
    print(f"🌐 服务地址: ws://{HOST}:{PORT}/a/agent/interaction/streaming")
    print(f"📌 等待连接...\n")
    
    # 配置服务器，忽略连接错误日志
    import logging
    logging.getLogger("websockets").setLevel(logging.ERROR)
    
    async with websockets.serve(
        handle_connection, 
        HOST, 
        PORT,
        logger=None  # 禁用默认日志
    ):
        await asyncio.Future()  # 永久运行


if __name__ == "__main__":
    asyncio.run(main())
