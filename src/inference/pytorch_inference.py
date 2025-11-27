"""
PyTorch 推理引擎 - 支持 CUDA、MPS 和 CPU
适用于 NVIDIA GPU、Apple Silicon 和通用 CPU
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import List, Dict, Optional
import sys
from pathlib import Path

# 添加父目录到路径以导入 logger
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger, get_chat_logger, setup_chat_logger


class PyTorchInference:
    """PyTorch 推理引擎"""
    
    def __init__(
        self,
        model_id: str = "Qwen/Qwen2.5-1.5B-Instruct",
        torch_dtype: str = "float16",
        device: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
        do_sample: bool = True,
        cache_dir: Optional[str] = None,
    ):
        """
        初始化 PyTorch 推理引擎
        
        Args:
            model_id: 模型 ID
            torch_dtype: 数据类型 (float16/float32/bfloat16)
            device: 设备 (None=自动检测, mps, cuda, cpu)
            max_new_tokens: 最大生成 token 数
            temperature: 温度参数
            top_p: top-p 采样
            do_sample: 是否使用采样
            cache_dir: 模型缓存目录 (None=使用默认 ./models)
        """
        self.model_id = model_id
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self.top_p = top_p
        self.do_sample = do_sample
        self.cache_dir = cache_dir or "./models"
        self.logger = get_logger()
        
        # 记录初始化信息
        self.logger.info(f"初始化 PyTorch 推理引擎 - 模型: {model_id}")
        
        # 设置设备
        self.device = self._setup_device(device)
        
        # 设置数据类型
        self.torch_dtype = self._get_torch_dtype(torch_dtype)
        
        # 加载模型和分词器
        print(f"⏳ 正在加载模型: {model_id} ...")
        self._load_model()
        print(f"🚀 模型加载完成!当前运行设备: {self.device}")
    
    def _setup_device(self, device: Optional[str] = None) -> str:
        """检查并设置设备"""
        if device is not None:
            return device
        
        if torch.backends.mps.is_available():
            self.logger.info("检测到 Apple Silicon (MPS) 加速设备")
            print("✅ 成功检测到 Apple Silicon (MPS) 加速设备")
            return "mps"
        elif torch.cuda.is_available():
            self.logger.info("检测到 CUDA 设备")
            print("✅ 检测到 CUDA 设备")
            return "cuda"
        else:
            self.logger.warning("未检测到加速设备,将使用 CPU")
            print("⚠️  未检测到加速设备,将使用 CPU (速度较慢)")
            return "cpu"
    
    def _get_torch_dtype(self, dtype_str: str):
        """获取 torch 数据类型"""
        dtype_map = {
            "float16": torch.float16,
            "float32": torch.float32,
            "bfloat16": torch.bfloat16,
        }
        return dtype_map.get(dtype_str, torch.float16)
    
    def _load_model(self):
        """加载模型和分词器"""
        import os
        try:
            self.logger.info(f"开始加载模型: {self.model_id}")
            
            # 设置缓存目录结构
            cache_dir_abs = os.path.abspath(self.cache_dir)
            hub_dir = os.path.join(cache_dir_abs, 'hub')
            os.makedirs(hub_dir, exist_ok=True)
            
            self.logger.info(f"缓存目录: {hub_dir}")
            
            # 首先检查本地缓存是否存在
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
                    # 使用 snapshot_download 获取本地路径，强制离线模式
                    from huggingface_hub import snapshot_download
                    local_path = snapshot_download(
                        self.model_id,
                        cache_dir=hub_dir,
                        local_files_only=True  # 强制只使用本地文件
                    )
                    self.logger.info(f"本地模型路径: {local_path}")
                    
                    # 加载分词器(使用本地路径)
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        local_path,
                        trust_remote_code=True
                    )
                    
                    # 加载模型(使用本地路径)
                    self.model = AutoModelForCausalLM.from_pretrained(
                        local_path,
                        torch_dtype=self.torch_dtype,
                        device_map="auto",
                        trust_remote_code=True
                    )
                    self.logger.info(f"✅ 成功从本地加载模型 - 设备: {self.device}, 数据类型: {self.torch_dtype}")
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
                
                # 加载分词器(使用本地路径)
                self.tokenizer = AutoTokenizer.from_pretrained(
                    local_path,
                    trust_remote_code=True
                )
                self.logger.info("分词器加载成功")
                
                # 加载模型(使用本地路径)
                self.model = AutoModelForCausalLM.from_pretrained(
                    local_path,
                    torch_dtype=self.torch_dtype,
                    device_map="auto",
                    trust_remote_code=True
                )
                self.logger.info(f"✅ 模型下载并加载成功 - 设备: {self.device}, 数据类型: {self.torch_dtype}")
            
            # 确保模型在正确的设备上
            if self.device == "mps" and self.model.device.type != "mps":
                self.model.to(self.device)
                self.logger.info(f"模型已移动到 {self.device} 设备")
            
        except Exception as e:
            self.logger.error(f"模型加载失败: {str(e)}")
            print(f"❌ 模型加载失败: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        do_sample: Optional[bool] = None,
    ) -> str:
        """
        生成文本
        
        Args:
            prompt: 输入提示
            max_new_tokens: 最大生成 token 数
            temperature: 温度参数
            top_p: top-p 采样
            do_sample: 是否使用采样
            
        Returns:
            生成的文本
        """
        # 使用传入参数或默认值
        max_new_tokens = max_new_tokens or self.max_new_tokens
        temperature = temperature or self.temperature
        top_p = top_p or self.top_p
        do_sample = do_sample if do_sample is not None else self.do_sample
        
        # 编码输入
        self.logger.debug(f"生成请求 - 提示长度: {len(prompt)} 字符")
        model_inputs = self.tokenizer([prompt], return_tensors="pt").to(self.device)
        input_token_count = model_inputs.input_ids.shape[1]
        self.logger.debug(f"输入 token 数: {input_token_count}")
        
        # 生成
        with torch.no_grad():
            generated_ids = self.model.generate(
                model_inputs.input_ids,
                max_new_tokens=max_new_tokens,
                do_sample=do_sample,
                temperature=temperature,
                top_p=top_p
            )
        
        # 解码输出(只保留新生成的部分)
        generated_ids = [
            output_ids[len(input_ids):]
            for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
        ]
        
        output_token_count = generated_ids[0].shape[0]
        self.logger.debug(f"生成 token 数: {output_token_count}")
        
        response = self.tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
        self.logger.debug(f"生成响应 - 响应长度: {len(response)} 字符")
        
        return response
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        do_sample: Optional[bool] = None,
    ) -> str:
        """
        对话模式生成
        
        Args:
            messages: 对话历史 [{"role": "user", "content": "..."}, ...]
            max_new_tokens: 最大生成 token 数
            temperature: 温度参数
            top_p: top-p 采样
            do_sample: 是否使用采样
            
        Returns:
            生成的回复
        """
        # 应用对话模板
        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )
        
        return self.generate(prompt, max_new_tokens, temperature, top_p, do_sample)
    
    def interactive_chat(self, system_prompt: str = "你是一个乐于助人的AI助手。", log_chat: bool = True):
        """交互式对话
        
        Args:
            system_prompt: 系统提示
            log_chat: 是否记录对话日志
        """
        import os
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
                response = self.chat(messages)
                print(f"🤖 AI: {response}")
                
                # 添加助手回复到历史
                messages.append({"role": "assistant", "content": response})
                
                # 记录对话
                if chat_logger:
                    chat_logger.log_chat_turn(user_input, response)
                
            except KeyboardInterrupt:
                print("\n👋 再见!")
                if chat_logger:
                    chat_logger.end_session("用户中断(Ctrl+C)")
                break
            except Exception as e:
                print(f"❌ 发生错误: {e}")
                if chat_logger:
                    chat_logger.chat_logger.info(f"[错误] {e}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="PyTorch 推理引擎")
    parser.add_argument(
        "--model",
        type=str,
        default="Qwen/Qwen2.5-1.5B-Instruct",
        help="模型 ID"
    )
    parser.add_argument(
        "--device",
        type=str,
        default=None,
        choices=["mps", "cuda", "cpu"],
        help="设备 (默认自动检测)"
    )
    parser.add_argument(
        "--dtype",
        type=str,
        default="float16",
        choices=["float16", "float32", "bfloat16"],
        help="数据类型"
    )
    
    args = parser.parse_args()
    
    try:
        # 创建推理引擎
        inference = PyTorchInference(
            model_id=args.model,
            device=args.device,
            torch_dtype=args.dtype
        )
        
        # 启动交互式对话
        inference.interactive_chat()
        
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
