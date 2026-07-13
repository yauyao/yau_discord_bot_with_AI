import requests
import json

# Ollama API 地址
OLLAMA_HOST = "http://192.168.0.106:11434"

def test_connection():
    """测试连接"""
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags")
        if response.status_code == 200:
            print("✅ 连接成功！")
            models = response.json()
            print(f"可用模型: {models}")
            return True
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False

def list_models():
    """列出所有模型"""
    response = requests.get(f"{OLLAMA_HOST}/api/tags")
    if response.status_code == 200:
        models = response.json()
        print("\n📦 已安装的模型:")
        for model in models.get('models', []):
            print(f"  - {model['name']} ({model['size']/1e9:.2f} GB)")
    return response.json()

def generate_text(prompt, model="deepseek-r1"):
    """生成文本（流式）"""
    print(f"\n🤖 正在生成响应...")
    print("-" * 50)
    
    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": True
        },
        stream=True
    )
    
    full_response = ""
    for line in response.iter_lines():
        if line:
            data = json.loads(line)
            if 'response' in data:
                print(data['response'], end='', flush=True)
                full_response += data['response']
            if data.get('done', False):
                print("\n" + "-" * 50)
                print(f"⏱️  生成耗时: {data.get('total_duration', 0)/1e9:.2f}秒")
                break
    return full_response

def chat_with_model():
    """交互式对话"""
    print("\n💬 开始对话 (输入 'quit' 或 'exit' 退出)")
    print("-" * 50)
    
    messages = []
    while True:
        user_input = input("\n👤 你: ")
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 再见！")
            break
        
        messages.append({"role": "user", "content": user_input})
        
        response = requests.post(
            f"{OLLAMA_HOST}/api/chat",
            json={
                "model": "deepseek-r1",
                "messages": messages,
                "stream": True
            },
            stream=True
        )
        
        print("🤖 助手: ", end='')
        assistant_response = ""
        for line in response.iter_lines():
            if line:
                data = json.loads(line)
                if 'message' in data and 'content' in data['message']:
                    content = data['message']['content']
                    print(content, end='', flush=True)
                    assistant_response += content
                if data.get('done', False):
                    print()
                    messages.append({"role": "assistant", "content": assistant_response})
                    break

def test_different_models():
    """测试不同模型"""
    models = ["deepseek-r1"]  # 添加其他已安装的模型
    
    for model in models:
        print(f"\n🧪 测试模型: {model}")
        print("-" * 50)
        try:
            response = requests.post(
                f"{OLLAMA_HOST}/api/generate",
                json={
                    "model": model,
                    "prompt": "用一句话介绍你自己",
                    "stream": False
                }
            )
            if response.status_code == 200:
                data = response.json()
                print(f"回复: {data.get('response', '')[:100]}...")
            else:
                print(f"❌ 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    print("🚀 Ollama Python 测试工具")
    print("=" * 60)
    
    # 1. 测试连接
    if not test_connection():
        exit()
    
    # 2. 列出模型
    list_models()
    
    # 3. 选择功能
    while True:
        print("\n📋 选择功能:")
        print("  1. 生成文本（单次）")
        print("  2. 交互式对话")
        print("  3. 测试所有模型")
        print("  4. 退出")
        
        choice = input("\n请选择 (1-4): ")
        
        if choice == "1":
            prompt = input("输入提示词: ")
            generate_text(prompt)
        elif choice == "2":
            chat_with_model()
        elif choice == "3":
            test_different_models()
        elif choice == "4":
            print("👋 再见！")
            break
        else:
            print("❌ 无效选择，请重试")