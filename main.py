import warnings
import logging
from pathlib import Path
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory

# 导入配置管理器
from config_manager import get_config

# 忽略警告
warnings.filterwarnings("ignore", category=DeprecationWarning)

class OllamaChat:
    """Ollama 聊天客户端"""
    
    def __init__(self, config_path="config.yaml"):
        # 加载配置
        self.config = get_config()
        
        # 设置日志
        self._setup_logging()
        
        # 初始化 LLM
        self.llm = self._init_llm()
        
        # 对话历史存储
        self.history_store = {}
        
        # 创建聊天链
        self.chain = self._create_chain()
        
        self.logger.info("✅ Ollama 聊天客户端初始化成功")
    
    def _setup_logging(self):
        """设置日志"""
        log_config = self.config.get_logging_config()
        logging.basicConfig(
            level=getattr(logging, log_config.get('level', 'INFO')),
            format=log_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
            filename=log_config.get('file'),
            filemode='a'
        )
        self.logger = logging.getLogger(__name__)
    
    def _init_llm(self):
        """初始化 LLM"""
        ollama_config = self.config.get_ollama_config()
        langchain_config = self.config.get_langchain_config()
        
        return ChatOpenAI(
            model=ollama_config['model'],
            base_url=ollama_config['base_url'],
            api_key="ollama",
            temperature=ollama_config['temperature'],
            timeout=ollama_config.get('timeout', 60),
            streaming=langchain_config.get('streaming', True),
            max_tokens=langchain_config.get('max_tokens', 2048),
            top_p=langchain_config.get('top_p', 0.9)
        )
    
    def _create_chain(self):
        """创建对话链"""
        chat_config = self.config.get_chat_config()
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", chat_config['system_prompt']),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}")
        ])
        
        chain = prompt | self.llm
        
        return chain
    
    def get_session_history(self, session_id: str):
        """获取会话历史"""
        if session_id not in self.history_store:
            self.history_store[session_id] = InMemoryChatMessageHistory()
        return self.history_store[session_id]
    
    def chat(self, message: str, session_id: Optional[str] = None):
        """发送消息并获取回复"""
        if session_id is None:
            session_id = self.config.get_chat_config()['session_id']
        
        chain_with_history = RunnableWithMessageHistory(
            self.chain,
            self.get_session_history,
            input_messages_key="input",
            history_messages_key="history",
        )
        
        config = {"configurable": {"session_id": session_id}}
        
        try:
            response = chain_with_history.invoke(
                {"input": message},
                config=config
            )
            return response.content
        except Exception as e:
            self.logger.error(f"对话出错: {e}")
            return f"❌ 错误: {str(e)}"
    
    def stream_chat(self, message: str, session_id: Optional[str] = None):
        """流式对话"""
        if session_id is None:
            session_id = self.config.get_chat_config()['session_id']
        
        chain_with_history = RunnableWithMessageHistory(
            self.chain,
            self.get_session_history,
            input_messages_key="input",
            history_messages_key="history",
        )
        
        config = {"configurable": {"session_id": session_id}}
        
        try:
            for chunk in chain_with_history.stream(
                {"input": message},
                config=config
            ):
                yield chunk.content
        except Exception as e:
            self.logger.error(f"流式对话出错: {e}")
            yield f"❌ 错误: {str(e)}"
    
    def get_history(self, session_id: Optional[str] = None):
        """获取对话历史"""
        if session_id is None:
            session_id = self.config.get_chat_config()['session_id']
        
        if session_id in self.history_store:
            messages = self.history_store[session_id].messages
            return [{"role": msg.type, "content": msg.content} for msg in messages]
        return []
    
    def clear_history(self, session_id: Optional[str] = None):
        """清空对话历史"""
        if session_id is None:
            session_id = self.config.get_chat_config()['session_id']
        
        if session_id in self.history_store:
            self.history_store[session_id].clear()

def main():
    """主函数 - 交互式对话"""
    print("="*60)
    print("🤖 Ollama + LangChain 对话系统")
    print(f"📋 配置文件: config.yaml")
    print("💡 输入 'quit' 退出, 'clear' 清空历史, 'history' 查看历史")
    print("="*60)
    
    # 创建聊天客户端
    chat = OllamaChat()
    
    # 主循环
    while True:
        try:
            user_input = input("\n👤 你: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 再见！")
                break
            
            if user_input.lower() == 'clear':
                chat.clear_history()
                print("🧹 对话历史已清空")
                continue
            
            if user_input.lower() == 'history':
                history = chat.get_history()
                print("\n📜 对话历史:")
                for msg in history:
                    print(f"{msg['role']}: {msg['content'][:50]}...")
                continue
            
            # 流式输出
            print("🤖 助手: ", end="", flush=True)
            full_response = ""
            for chunk in chat.stream_chat(user_input):
                print(chunk, end="", flush=True)
                full_response += chunk
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")

if __name__ == "__main__":
    main()