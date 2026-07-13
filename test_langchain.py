from main import OllamaChat

# 创建聊天客户端
chat = OllamaChat()

# 单次对话
response = chat.chat("你好，请介绍一下你自己")
print(response)

# 流式对话
for chunk in chat.stream_chat("写一首诗"):
    print(chunk, end="")