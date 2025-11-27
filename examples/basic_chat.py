"""
基础对话示例
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.inference.pytorch_inference import PyTorchInference


def basic_chat_example():
    """基础对话示例"""
    print("=" * 60)
    print("基础对话示例")
    print("=" * 60)
    
    # 创建推理引擎
    inference = PyTorchInference(
        model_id="Qwen/Qwen2.5-1.5B-Instruct"
    )
    
    # 单轮对话
    print("\n1. 单轮对话:")
    response = inference.generate("你好,请介绍一下你自己")
    print(f"用户: 你好,请介绍一下你自己")
    print(f"AI: {response}")
    
    # 多轮对话
    print("\n2. 多轮对话:")
    messages = [
        {"role": "system", "content": "你是一个友好的AI助手"},
        {"role": "user", "content": "什么是机器学习?"}
    ]
    
    response = inference.chat(messages)
    print(f"用户: 什么是机器学习?")
    print(f"AI: {response}")
    
    # 继续对话
    messages.append({"role": "assistant", "content": response})
    messages.append({"role": "user", "content": "能举个例子吗?"})
    
    response = inference.chat(messages)
    print(f"\n用户: 能举个例子吗?")
    print(f"AI: {response}")


if __name__ == "__main__":
    basic_chat_example()
