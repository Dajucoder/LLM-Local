"""
配置管理器测试
"""

import sys
from pathlib import Path
import tempfile
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.config_manager import ConfigManager


def test_load_default_config():
    """测试加载默认配置"""
    config = ConfigManager()
    assert config.get("model.default_model") is not None
    print(f"✅ 默认配置加载成功")


def test_get_config():
    """测试获取配置值"""
    config = ConfigManager()
    model_id = config.get("model.default_model")
    assert model_id is not None
    print(f"✅ 配置值获取: {model_id}")


def test_set_config():
    """测试设置配置值"""
    config = ConfigManager()
    config.set("test.key", "test_value")
    assert config.get("test.key") == "test_value"
    print(f"✅ 配置值设置成功")


def test_save_and_load_config():
    """测试保存和加载配置"""
    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        temp_config_path = f.name
    
    try:
        # 创建并保存配置
        config1 = ConfigManager()
        config1.set("model.default_model", "test-model")
        config1.save_config(temp_config_path)
        
        # 加载配置
        config2 = ConfigManager(temp_config_path)
        assert config2.get("model.default_model") == "test-model"
        print(f"✅ 配置保存和加载成功")
    finally:
        # 清理临时文件
        if os.path.exists(temp_config_path):
            os.unlink(temp_config_path)


def test_get_model_config():
    """测试获取模型配置"""
    config = ConfigManager()
    model_config = config.get_model_config()
    assert "default_model" in model_config
    assert "temperature" in model_config
    print(f"✅ 模型配置获取成功")


def test_print_config():
    """测试打印配置"""
    config = ConfigManager()
    config.print_config()
    print("✅ 配置打印成功")


if __name__ == "__main__":
    print("运行配置管理器测试...\n")
    test_load_default_config()
    test_get_config()
    test_set_config()
    test_save_and_load_config()
    test_get_model_config()
    print()
    test_print_config()
    print("\n✅ 所有测试通过!")
