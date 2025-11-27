#!/usr/bin/env python3
"""测试本地模型加载"""
import os
import sys

# 设置环境变量
os.environ['HF_HOME'] = os.path.abspath('./models')
os.environ['HF_HUB_CACHE'] = os.path.abspath('./models/hub')
os.environ['TRANSFORMERS_CACHE'] = os.path.abspath('./models/hub')

from src.inference.mlx_inference import MLXInference

print("测试 MLX 本地模型加载...")
print(f"缓存目录: {os.environ['HF_HUB_CACHE']}")
print()

try:
    inference = MLXInference(
        model_id="Qwen/Qwen2.5-1.5B-Instruct",
        cache_dir="./models"
    )
    print("\n✅ 模型加载成功!")
    print("\n测试生成:")
    response = inference.generate("你好", max_tokens=20, stream=False)
    print(f"AI: {response}")
except Exception as e:
    print(f"\n❌ 加载失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
