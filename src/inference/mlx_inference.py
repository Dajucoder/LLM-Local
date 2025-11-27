"""
MLX 推理引擎 - 专为 Apple Silicon 优化
使用 Apple 的 MLX 框架实现极致性能
"""

import os
from typing import List, Dict, Optional
import sys
from pathlib import Path

# 添加父目录到路径以导入 logger
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger, get_chat_logger, setup_chat_logger

# 注意: mlx_lm 和 transformers 的导入会在 __init__ 中进行
# 这样可以在导入前设置环境变量


class MLXInference:
    """MLX 推理引擎 - Apple Silicon 专用"""
    
    def __init__(
        self,
        model_id: str = "Qwen/Qwen2.5-1.5B-Instruct",
        max_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
        cache_dir: Optional[str] = None,
    ):
        """
        初始化 MLX 推理引擎
        
        Args:
            model_id: 模型 ID (支持 HuggingFace 模型或 mlx-community 量化模型)
            max_tokens: 最大生成 token 数
            temperature: 温度参数
            top_p: top-p 采样
            cache_dir: 模型缓存目录 (None=使用默认 ./models)
        """
        self.model_id = model_id
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.top_p = top_p
        self.cache_dir = os.path.abspath(cache_dir or "./models")
        self.logger = get_logger()
        
        # 创建缓存目录结构
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # 在导入 HuggingFace 库之前设置环境变量
        # HF_HOME 应该指向包含 hub 子目录的父目录
        os.environ['HF_HOME'] = self.cache_dir
        os.environ['HF_HUB_CACHE'] = os.path.join(self.cache_dir, 'hub')
        os.environ['TRANSFORMERS_CACHE'] = os.path.join(self.cache_dir, 'hub')
        
        # 记录初始化信息
        self.logger.info(f"初始化 MLX 推理引擎 - 模型: {model_id}")
        self.logger.info(f"缓存目录: {self.cache_dir}")
        
        # 加载模型和分词器
        print(f"⏳ 正在使用 MLX 加载模型: {model_id} ...")
        self._load_model()
        print("🚀 模型加载完毕!(MLX 原生加速中)")
    
    def _load_model(self):
        """加载模型和分词器"""
        try:
            # 在这里导入 mlx_lm,此时环境变量已经设置好
            from mlx_lm import load, stream_generate
            from mlx_lm.sample_utils import make_sampler
            
            # 将 stream_generate 和 make_sampler 保存为实例变量供后续使用
            self._stream_generate_func = stream_generate
            self._make_sampler = make_sampler
            
            self.logger.info(f"开始加载模型: {self.model_id}")
            self.logger.info(f"缓存目录: {os.path.join(self.cache_dir, 'hub')}")
            
            # 创建缓存目录结构
            hub_dir = os.path.join(self.cache_dir, 'hub')
            os.makedirs(hub_dir, exist_ok=True)
            
            # 首先尝试从本地加载
            try:
                self.logger.info("尝试从本地缓存加载模型...")
                # 检查本地是否有模型
                from huggingface_hub import scan_cache_dir
                cache_info = scan_cache_dir(hub_dir)
                
                model_exists = False
                for repo in cache_info.repos:
                    if repo.repo_id == self.model_id:
                        model_exists = True
                        self.logger.info(f"✅ 找到本地模型: {self.model_id}")
                        break
                
                if model_exists:
                    # 使用本地模型，设置 local_files_only=True 强制离线加载
                    from huggingface_hub import snapshot_download
                    local_path = snapshot_download(
                        self.model_id,
                        cache_dir=hub_dir,
                        local_files_only=True  # 强制只使用本地文件
                    )
                    self.logger.info(f"本地模型路径: {local_path}")
                    self.model, self.tokenizer = load(
                        local_path,  # 使用本地路径而非模型 ID
                        tokenizer_config={"trust_remote_code": True}
                    )
                    self.logger.info("✅ 成功从本地加载模型")
                else:
                    raise FileNotFoundError("本地未找到模型")
                    
            except Exception as local_error:
                # 本地加载失败,从网络下载
                self.logger.warning(f"本地加载失败: {local_error}")
                self.logger.info("从 HuggingFace 下载模型...")
                
                # 使用 snapshot_download 下载到指定目录
                from huggingface_hub import snapshot_download
                local_path = snapshot_download(
                    self.model_id,
                    cache_dir=hub_dir,  # 指定缓存目录
                )
                self.logger.info(f"模型下载完成，路径: {local_path}")
                
                # 使用下载后的本地路径加载
                self.model, self.tokenizer = load(
                    local_path,
                    tokenizer_config={"trust_remote_code": True}
                )
                self.logger.info("✅ 模型下载并加载成功")
        except Exception as e:
            self.logger.error(f"模型加载失败: {str(e)}")
            print(f"❌ 模型加载失败: {e}")
            print("提示: 如果是 HuggingFace 模型,首次加载需要下载和转换,请耐心等待")
            print("建议: 使用 mlx-community 的预转换模型以获得更快的加载速度")
            print("例如: mlx-community/Qwen2.5-1.5B-Instruct-4bit")
            raise
    
    def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        stream: bool = False,
    ) -> str:
        """
        生成文本
        
        Args:
            prompt: 输入提示
            max_tokens: 最大生成 token 数
            temperature: 温度参数
            top_p: top-p 采样
            stream: 是否流式输出
            
        Returns:
            生成的文本
        """
        max_tokens = max_tokens or self.max_tokens
        temperature = temperature or self.temperature
        top_p = top_p or self.top_p
        
        self.logger.debug(f"生成请求 - 提示长度: {len(prompt)} 字符, max_tokens: {max_tokens}")
        
        # 创建采样器（新版 mlx_lm API）
        sampler = self._make_sampler(temp=temperature, top_p=top_p)
        
        if stream:
            # 流式生成
            response = ""
            for result in self._stream_generate_func(
                self.model,
                self.tokenizer,
                prompt=prompt,
                max_tokens=max_tokens,
                sampler=sampler,
            ):
                # 新版 API 返回 GenerationResponse 对象
                text = result.text if hasattr(result, 'text') else str(result)
                print(text, end="", flush=True)
                response += text
            print()  # 换行
            return response
        else:
            # 一次性生成
            response = ""
            for result in self._stream_generate_func(
                self.model,
                self.tokenizer,
                prompt=prompt,
                max_tokens=max_tokens,
                sampler=sampler,
            ):
                # 新版 API 返回 GenerationResponse 对象
                text = result.text if hasattr(result, 'text') else str(result)
                response += text
            return response
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        stream: bool = False,
    ) -> str:
        """
        对话模式生成
        
        Args:
            messages: 对话历史 [{"role": "user", "content": "..."}, ...]
            max_tokens: 最大生成 token 数
            temperature: 温度参数
            top_p: top-p 采样
            stream: 是否流式输出
            
        Returns:
            生成的回复
        """
        # 应用对话模板
        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )
        
        return self.generate(prompt, max_tokens, temperature, top_p, stream)
    
    def interactive_chat(
        self,
        system_prompt: str = "你是一个基于 Apple MLX 框架运行的高效 AI 助手。",
        stream: bool = True,
        log_chat: bool = True
    ):
        """交互式对话
        
        Args:
            system_prompt: 系统提示
            stream: 是否流式输出
            log_chat: 是否记录对话日志
        """
        print("--------------------------------------------------")
        print("开始对话 (输入 'quit' 或 'exit' 退出):")
        
        # 初始化对话日志
        chat_logger = None
        if log_chat:
            setup_chat_logger(os.path.dirname(self.cache_dir) + "/logs" if self.cache_dir else "./logs")
            chat_logger = get_chat_logger()
            chat_logger.start_session(self.model_id, system_prompt)
        
        messages = [{"role": "system", "content": system_prompt}]
        
        while True:
            try:
                user_input = input("\n👤 你: ")
                if user_input.lower() in ["quit", "exit"]:
                    print("👋 再见!")
                    if chat_logger:
                        chat_logger.end_session("用户主动退出")
                    break
                
                if not user_input.strip():
                    continue
                
                # 添加用户消息
                messages.append({"role": "user", "content": user_input})
                
                # 生成回复
                print("🤖 AI: ", end="", flush=True)
                response = self.chat(messages, stream=stream)
                
                if not stream:
                    print(response)
                
                # 添加助手回复到历史
                messages.append({"role": "assistant", "content": response})
                
                # 记录对话
                if chat_logger:
                    chat_logger.log_chat_turn(user_input, response)
                
            except KeyboardInterrupt:
                print("\n🛑 生成已中断")
                # 允许继续对话
                continue
            except EOFError:
                print("\n👋 再见!")
                if chat_logger:
                    chat_logger.end_session("输入结束(EOF)")
                break
            except Exception as e:
                print(f"\n❌ 发生错误: {e}")
                if chat_logger:
                    chat_logger.chat_logger.info(f"[错误] {e}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="MLX 推理引擎 (Apple Silicon)")
    parser.add_argument(
        "--model",
        type=str,
        default="Qwen/Qwen2.5-1.5B-Instruct",
        help="模型 ID (支持 HuggingFace 模型或 mlx-community 量化模型)"
    )
    parser.add_argument(
        "--no-stream",
        action="store_true",
        help="禁用流式输出"
    )
    
    args = parser.parse_args()
    
    try:
        # 创建推理引擎
        inference = MLXInference(model_id=args.model)
        
        # 启动交互式对话
        inference.interactive_chat(stream=not args.no_stream)
        
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
