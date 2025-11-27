"""
代码生成助手示例
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.inference.pytorch_inference import PyTorchInference


def code_assistant_example():
    """代码生成助手示例"""
    print("=" * 60)
    print("代码生成助手示例")
    print("=" * 60)
    
    # 创建代码助手 (低温度,更确定的输出)
    code_assistant = PyTorchInference(
        model_id="Qwen/Qwen2.5-1.5B-Instruct",
        temperature=0.2,
        max_new_tokens=2048
    )
    
    # 示例 1: 算法实现
    print("\n示例 1: 实现快速排序")
    print("-" * 60)
    
    messages = [
        {
            "role": "system",
            "content": "你是一个专业的Python编程助手。请提供清晰、可运行的代码,并添加注释。"
        },
        {
            "role": "user",
            "content": "写一个Python函数实现快速排序算法"
        }
    ]
    
    response = code_assistant.chat(messages)
    print(response)
    
    # 示例 2: 代码解释
    print("\n\n示例 2: 解释代码")
    print("-" * 60)
    
    code_to_explain = """
def factorial(n):
    return 1 if n <= 1 else n * factorial(n - 1)
"""
    
    messages = [
        {
            "role": "system",
            "content": "你是一个代码解释专家。请详细解释代码的工作原理。"
        },
        {
            "role": "user",
            "content": f"请解释这段代码:\n\n{code_to_explain}"
        }
    ]
    
    response = code_assistant.chat(messages)
    print(response)
    
    # 示例 3: Bug 修复
    print("\n\n示例 3: 修复代码错误")
    print("-" * 60)
    
    buggy_code = """
def divide(a, b):
    return a / b  # 可能出现除零错误
"""
    
    messages = [
        {
            "role": "system",
            "content": "你是一个代码审查专家。请找出问题并提供修复方案。"
        },
        {
            "role": "user",
            "content": f"这段代码有什么问题?如何改进?\n\n{buggy_code}"
        }
    ]
    
    response = code_assistant.chat(messages)
    print(response)


if __name__ == "__main__":
    code_assistant_example()
