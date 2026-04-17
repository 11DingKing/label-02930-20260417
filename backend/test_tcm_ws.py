#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TCM WebSocket 流式接口测试脚本
用于测试中医智能问诊 WebSocket 接口
"""

import asyncio
import json
import uuid
import re
import ssl
from datetime import datetime
from pathlib import Path

try:
    import websockets
except ImportError:
    print("❌ 请先安装 websockets: pip install websockets")
    exit(1)

# 创建不验证证书的 SSL 上下文（用于测试自签名证书）
SSL_CONTEXT = ssl.create_default_context()
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE


# ==================== 配置区 ====================

# WebSocket 接口地址
# 真实服务器（目前有数据库问题）: ws://115.190.226.72:8001/a/agent/interaction/streaming
# Mock 服务器（本地测试）: ws://localhost:8001/a/agent/interaction/streaming
WS_URL = "ws://mock-server:8001/a/agent/interaction/streaming"

# 连接参数
USER_ID = str(uuid.uuid4())  # 用户ID，可自定义
CONVERSATION_ID = str(uuid.uuid4())  # 会话ID，可自定义
TCM_ROUGHLY_ROUNDS = 2  # 粗略问诊轮数
TCM_DETAIL_ROUNDS = 3   # 精细问诊轮数

# 测试数据文件路径
SYMPTOMS_FILE = Path(__file__).parent / "data" / "symptoms.json"


# ==================== 工具函数 ====================

def load_symptoms() -> list:
    """加载病症测试数据"""
    if not SYMPTOMS_FILE.exists():
        print(f"⚠️ 病症数据文件不存在: {SYMPTOMS_FILE}")
        return []
    
    with open(SYMPTOMS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get("symptoms", [])


def extract_answer(json_str: str) -> str:
    """从JSON字符串中提取answer字段"""
    try:
        # 使用正则表达式提取 answer 内容
        match = re.search(r'"answer"\s*:\s*"([^"]*)"', json_str)
        if match:
            return match.group(1)
    except Exception:
        pass
    return ""


def parse_response(message: str) -> dict:
    """解析WebSocket返回的JSON消息"""
    try:
        return json.loads(message)
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析错误: {e}")
        return {}


def print_header(title: str):
    """打印分隔标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_config():
    """打印当前配置"""
    print_header("测试配置")
    print(f"  接口地址: {WS_URL}")
    print(f"  用户ID: {USER_ID}")
    print(f"  会话ID: {CONVERSATION_ID}")
    print(f"  粗略问诊轮数: {TCM_ROUGHLY_ROUNDS}")
    print(f"  精细问诊轮数: {TCM_DETAIL_ROUNDS}")


# ==================== WebSocket 测试 ====================

async def test_single_symptom(symptom: dict, ws_url: str) -> dict:
    """测试单个病症描述"""
    
    symptom_id = symptom.get("id", 0)
    category = symptom.get("category", "未知")
    description = symptom.get("description", "")
    
    print(f"\n{'─' * 50}")
    print(f"📋 测试 #{symptom_id}: {category}")
    print(f"💬 病症描述: {description[:50]}...")
    print(f"{'─' * 50}")
    
    # 构建连接URL (带查询参数)
    connect_url = (
        f"{ws_url}"
        f"?conversation_id={CONVERSATION_ID}"
        f"&user_id={USER_ID}"
        f"&tcm_roughly_rounds={TCM_ROUGHLY_ROUNDS}"
        f"&tcm_detail_rounds={TCM_DETAIL_ROUNDS}"
    )
    
    result = {
        "symptom_id": symptom_id,
        "category": category,
        "input": description,
        "output": "",
        "voice_id": "",
        "agent_code": "",
        "success": False,
        "error": None,
        "chunks_count": 0
    }
    
    try:
        print("🔗 正在建立WebSocket连接...")
        
        # 根据协议选择是否使用 SSL
        ssl_context = SSL_CONTEXT if connect_url.startswith("wss://") else None
        
        async with websockets.connect(
            connect_url,
            ssl=ssl_context,
            ping_interval=20,
            ping_timeout=30,
            close_timeout=10
        ) as websocket:
            print("✅ WebSocket连接成功")
            
            # 发送病症描述
            send_message = json.dumps({
                "user_message": description
            }, ensure_ascii=False)
            
            print(f"📤 发送消息: {send_message[:80]}...")
            await websocket.send(send_message)
            
            # 接收流式响应
            full_answer = ""
            chunks_count = 0
            
            print("📥 接收流式响应:")
            print("-" * 40)
            
            async for message in websocket:
                chunks_count += 1
                response = parse_response(message)
                
                if not response:
                    continue
                
                code = response.get("code", -1)
                if code != 0:
                    error_msg = response.get("message", "未知错误")
                    print(f"❌ 接口返回错误: {error_msg}")
                    result["error"] = error_msg
                    break
                
                # 提取voice_id (只取第一次)
                if not result["voice_id"]:
                    result["voice_id"] = response.get("voice_id", "")
                
                data = response.get("data", {})
                status = data.get("status", "")
                answer = data.get("answer", "")
                agent_code = data.get("agent_code", "")
                thinking = data.get("thinking", "")
                
                # 记录agent_code
                if agent_code and not result["agent_code"]:
                    result["agent_code"] = agent_code
                
                # 拼接answer
                if answer:
                    full_answer += answer
                    print(answer, end="", flush=True)
                
                # 检测结束标识
                if status == "DONE":
                    print("\n" + "-" * 40)
                    print("✅ 流式传输完成 (status=DONE)")
                    result["success"] = True
                    break
            
            result["output"] = full_answer
            result["chunks_count"] = chunks_count
            
    except websockets.exceptions.ConnectionClosed as e:
        error_msg = f"连接关闭: {e.code} - {e.reason}"
        print(f"❌ {error_msg}")
        result["error"] = error_msg
        
    except websockets.exceptions.WebSocketException as e:
        error_msg = f"WebSocket异常: {str(e)}"
        print(f"❌ {error_msg}")
        result["error"] = error_msg
        
    except asyncio.TimeoutError:
        error_msg = "连接超时"
        print(f"❌ {error_msg}")
        result["error"] = error_msg
        
    except Exception as e:
        error_msg = f"未知错误: {str(e)}"
        print(f"❌ {error_msg}")
        result["error"] = error_msg
    
    return result


async def run_tests(symptom_ids: list = None, limit: int = None):
    """运行测试"""
    
    print_config()
    
    # 加载病症数据
    symptoms = load_symptoms()
    if not symptoms:
        print("❌ 没有可用的测试数据")
        return
    
    print(f"\n📂 已加载 {len(symptoms)} 条病症数据")
    
    # 筛选要测试的病症
    if symptom_ids:
        symptoms = [s for s in symptoms if s.get("id") in symptom_ids]
        print(f"📌 筛选指定ID: {symptom_ids}")
    
    if limit:
        symptoms = symptoms[:limit]
        print(f"📌 限制测试数量: {limit}")
    
    print_header(f"开始测试 ({len(symptoms)} 条)")
    
    # 执行测试
    results = []
    for symptom in symptoms:
        result = await test_single_symptom(symptom, WS_URL)
        results.append(result)
        
        # 间隔一下，避免请求过快
        await asyncio.sleep(1)
    
    # 打印测试报告
    print_header("测试报告")
    
    success_count = sum(1 for r in results if r["success"])
    fail_count = len(results) - success_count
    
    print(f"\n📊 测试统计:")
    print(f"   总计: {len(results)}")
    print(f"   成功: {success_count} ✅")
    print(f"   失败: {fail_count} ❌")
    print(f"   成功率: {success_count/len(results)*100:.1f}%")
    
    print(f"\n📝 详细结果:")
    for r in results:
        status = "✅" if r["success"] else "❌"
        print(f"   {status} #{r['symptom_id']} {r['category']}")
        if r["success"]:
            print(f"      回复片段数: {r['chunks_count']}")
            print(f"      回复长度: {len(r['output'])} 字符")
            print(f"      agent_code: {r['agent_code']}")
        else:
            print(f"      错误: {r['error']}")
    
    # 保存结果到文件
    output_file = Path(__file__).parent / "data" / "test_results.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "test_time": datetime.now().isoformat(),
            "config": {
                "ws_url": WS_URL,
                "user_id": USER_ID,
                "conversation_id": CONVERSATION_ID
            },
            "summary": {
                "total": len(results),
                "success": success_count,
                "failed": fail_count
            },
            "results": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 结果已保存到: {output_file}")


# ==================== 交互式测试 ====================

async def interactive_test():
    """交互式测试模式"""
    
    print_config()
    print_header("交互式测试模式")
    print("输入病症描述进行测试，输入 'quit' 或 'exit' 退出")
    
    while True:
        try:
            print("\n" + "─" * 50)
            user_input = input("💬 请输入病症描述: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 退出测试")
                break
            
            if not user_input:
                print("⚠️ 请输入有效的病症描述")
                continue
            
            # 构建临时测试数据
            symptom = {
                "id": 0,
                "category": "用户输入",
                "description": user_input
            }
            
            await test_single_symptom(symptom, WS_URL)
            
        except KeyboardInterrupt:
            print("\n👋 测试中断")
            break


# ==================== 主入口 ====================

def main():
    """主函数"""
    global USER_ID, CONVERSATION_ID, WS_URL
    import argparse
    
    parser = argparse.ArgumentParser(
        description="TCM WebSocket 流式接口测试工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python test_tcm_ws.py                    # 测试所有病症
  python test_tcm_ws.py -n 3               # 只测试前3个
  python test_tcm_ws.py -i 1 2 3           # 测试指定ID
  python test_tcm_ws.py --interactive      # 交互式测试
  python test_tcm_ws.py --user-id abc123   # 指定用户ID
        """
    )
    
    parser.add_argument(
        '-n', '--limit',
        type=int,
        help='限制测试数量'
    )
    
    parser.add_argument(
        '-i', '--ids',
        type=int,
        nargs='+',
        help='指定要测试的病症ID列表'
    )
    
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='交互式测试模式'
    )
    
    parser.add_argument(
        '--user-id',
        type=str,
        help='指定用户ID'
    )
    
    parser.add_argument(
        '--conversation-id',
        type=str,
        help='指定会话ID'
    )
    
    parser.add_argument(
        '--ws-url',
        type=str,
        default=WS_URL,
        help='WebSocket接口地址'
    )
    
    args = parser.parse_args()
    
    # 应用命令行参数
    if args.user_id:
        USER_ID = args.user_id
    if args.conversation_id:
        CONVERSATION_ID = args.conversation_id
    if args.ws_url:
        WS_URL = args.ws_url
    
    # 打印启动信息
    print("\n" + "█" * 60)
    print("  🏥 TCM WebSocket 流式接口测试工具")
    print("  📅 " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("█" * 60)
    
    # 运行测试
    if args.interactive:
        asyncio.run(interactive_test())
    else:
        asyncio.run(run_tests(
            symptom_ids=args.ids,
            limit=args.limit
        ))


if __name__ == "__main__":
    main()
