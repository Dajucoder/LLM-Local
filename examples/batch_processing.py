"""
批量处理示例
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.inference.pytorch_inference import PyTorchInference
from tqdm import tqdm


def batch_processing_example():
    """批量处理示例"""
    print("=" * 60)
    print("批量处理示例")
    print("=" * 60)
    
    # 创建推理引擎
    inference = PyTorchInference(
        model_id="Qwen/Qwen2.5-1.5B-Instruct",
        max_new_tokens=256
    )
    
    # 示例 1: 批量问答
    print("\n示例 1: 批量问答")
    print("-" * 60)
    
    questions = [
        "Python 是什么?",
        "什么是深度学习?",
        "如何开始学习编程?",
        "机器学习有哪些应用?",
        "什么是神经网络?"
    ]
    
    print(f"处理 {len(questions)} 个问题...\n")
    
    for i, question in enumerate(tqdm(questions), 1):
        response = inference.generate(question)
        print(f"\n问题 {i}: {question}")
        print(f"回答: {response[:100]}...")  # 只显示前100个字符
    
    # 示例 2: 批量翻译
    print("\n\n示例 2: 批量翻译")
    print("-" * 60)
    
    texts_to_translate = [
        "人工智能正在改变世界",
        "机器学习是人工智能的一个分支",
        "深度学习需要大量数据",
    ]
    
    translator_messages_template = [
        {
            "role": "system",
            "content": "你是一个专业的翻译助手,请将中文翻译成英文"
        }
    ]
    
    print(f"翻译 {len(texts_to_translate)} 段文本...\n")
    
    for text in texts_to_translate:
        messages = translator_messages_template.copy()
        messages.append({"role": "user", "content": text})
        
        translation = inference.chat(messages)
        print(f"中文: {text}")
        print(f"英文: {translation}\n")
    
    # 示例 3: 批量摘要
    print("\n示例 3: 批量摘要")
    print("-" * 60)
    
    articles = [
        "人工智能(AI)是计算机科学的一个分支,致力于创建能够执行通常需要人类智能的任务的系统。这些任务包括视觉感知、语音识别、决策制定和语言翻译等。",
        "机器学习是人工智能的一个子集,它使计算机能够从数据中学习并做出决策,而无需明确编程。深度学习是机器学习的一个分支,使用神经网络来处理数据。",
        "大语言模型是一种人工智能模型,通过分析大量文本数据来学习语言模式。这些模型可以生成文本、回答问题、翻译语言等。"
    ]
    
    summarizer_messages_template = [
        {
            "role": "system",
            "content": "你是一个文本摘要助手。请用一句话总结文本的核心内容。"
        }
    ]
    
    print(f"生成 {len(articles)} 篇文章的摘要...\n")
    
    for i, article in enumerate(articles, 1):
        messages = summarizer_messages_template.copy()
        messages.append({"role": "user", "content": article})
        
        summary = inference.chat(messages)
        print(f"文章 {i}:")
        print(f"原文: {article}")
        print(f"摘要: {summary}\n")


if __name__ == "__main__":
    try:
        batch_processing_example()
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请安装: pip install tqdm")
