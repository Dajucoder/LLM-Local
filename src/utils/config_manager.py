"""
配置管理器 - 管理应用配置
"""

import yaml
import os
from typing import Dict, Any, Optional
from pathlib import Path


class ConfigManager:
    """配置管理器"""
    
    DEFAULT_CONFIG = {
        "model": {
            "default_model": "Qwen/Qwen2.5-1.5B-Instruct",
            "torch_dtype": "float16",
            "max_new_tokens": 512,
            "temperature": 0.7,
            "top_p": 0.9,
            "do_sample": True,
        },
        "system": {
            "device_preference": "auto",  # auto, mps, cuda, cpu
            "backend_preference": "auto",  # auto, mlx, pytorch
        },
        "chat": {
            "system_prompt": "你是一个乐于助人的AI助手。",
            "stream": True,
        },
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path or self._get_default_config_path()
        self.config = self._load_config()
    
    def _get_default_config_path(self) -> str:
        """获取默认配置文件路径"""
        # 项目根目录下的 config/config.yaml
        project_root = Path(__file__).parent.parent.parent
        return str(project_root / "config" / "config.yaml")
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        # 如果配置文件存在,加载它
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    user_config = yaml.safe_load(f)
                    # 合并用户配置和默认配置
                    return self._merge_configs(self.DEFAULT_CONFIG.copy(), user_config)
            except Exception as e:
                print(f"⚠️  配置文件加载失败: {e}")
                print("使用默认配置")
        
        # 返回默认配置
        return self.DEFAULT_CONFIG.copy()
    
    def _merge_configs(self, base: Dict, override: Dict) -> Dict:
        """递归合并配置"""
        if override is None:
            return base
        
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                base[key] = self._merge_configs(base[key], value)
            else:
                base[key] = value
        
        return base
    
    def save_config(self, config_path: Optional[str] = None):
        """保存配置到文件"""
        save_path = config_path or self.config_path
        
        # 确保目录存在
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        try:
            with open(save_path, "w", encoding="utf-8") as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
            print(f"✅ 配置已保存到: {save_path}")
        except Exception as e:
            print(f"❌ 配置保存失败: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键,支持点号分隔的嵌套键 (如 'model.default_model')
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split(".")
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """
        设置配置值
        
        Args:
            key: 配置键,支持点号分隔的嵌套键
            value: 配置值
        """
        keys = key.split(".")
        config = self.config
        
        for k in keys[:-1]:
            if k not in config or not isinstance(config[k], dict):
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def get_model_config(self) -> Dict[str, Any]:
        """获取模型配置"""
        return self.config.get("model", {})
    
    def get_system_config(self) -> Dict[str, Any]:
        """获取系统配置"""
        return self.config.get("system", {})
    
    def get_chat_config(self) -> Dict[str, Any]:
        """获取对话配置"""
        return self.config.get("chat", {})
    
    def print_config(self):
        """打印当前配置"""
        print("=" * 60)
        print("⚙️  当前配置")
        print("=" * 60)
        print(yaml.dump(self.config, default_flow_style=False, allow_unicode=True))
        print("=" * 60)


def main():
    """测试配置管理器"""
    config_manager = ConfigManager()
    config_manager.print_config()


if __name__ == "__main__":
    main()
