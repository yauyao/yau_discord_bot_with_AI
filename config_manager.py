# config_manager.py
import os
import yaml
from pathlib import Path
from datetime import datetime

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path="config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
    def _load_config(self):
        """加载配置文件"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"配置文件 {self.config_path} 不存在")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        # 环境变量覆盖
        config = self._apply_env_overrides(config)
        return config
    
    def _apply_env_overrides(self, config):
        """环境变量覆盖配置"""
        # 如果设置了环境变量，优先使用
        if os.getenv("OLLAMA_HOST"):
            config['ollama']['host'] = os.getenv("OLLAMA_HOST")
        if os.getenv("OLLAMA_PORT"):
            config['ollama']['port'] = int(os.getenv("OLLAMA_PORT"))
        if os.getenv("OLLAMA_MODEL"):
            config['ollama']['model'] = os.getenv("OLLAMA_MODEL")
        return config
    
    def get_ollama_config(self):
        """获取 Ollama 配置"""
        ollama = self.config.get('ollama', {})
        return {
            'base_url': f"http://{ollama.get('host', 'localhost')}:{ollama.get('port', 11434)}/v1",
            'model': ollama.get('model', 'deepseek-r1:latest'),
            'temperature': ollama.get('temperature', 0.7),
            'timeout': ollama.get('timeout', 60)
        }
    
    def get_chat_config(self):
        """获取对话配置"""
        chat = self.config.get('chat', {})
        return {
            'system_prompt': chat.get('system_prompt', '你是一个乐于助人的AI助手。'),
            'session_id': chat.get('session_id', 'default-session'),
            'max_history': chat.get('max_history', 10)
        }
    
    def get_langchain_config(self):
        """获取 LangChain 配置"""
        return self.config.get('langchain', {})
    
    def get_logging_config(self):
        """获取日志配置，动态生成带日期的文件名"""
        log_config = self.config.get('logging', {})
        
        # 获取基础文件名
        log_file = log_config.get('file', 'logs/ollama.log')
        log_dir = Path(log_file).parent
        
        # 创建日志目录（如果不存在）
        if log_dir and not log_dir.exists():
            log_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成带日期的文件名
        date_str = datetime.now().strftime(log_config.get('date_format', '%Y%m%d'))
        file_name = f"{Path(log_file).stem}_{date_str}{Path(log_file).suffix}"
        
        # 组合完整路径
        if str(log_dir) != '.':
            full_path = log_dir / file_name
        else:
            full_path = Path(file_name)
        
        # 更新配置
        log_config['file'] = str(full_path)
        
        return log_config
    
    def update_config(self, section, key, value):
        """更新配置（运行时）"""
        if section not in self.config:
            self.config[section] = {}
        self.config[section][key] = value
        
        # 保存到文件
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)

# 单例模式
_config_manager = None

def get_config():
    """获取配置管理器单例"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager