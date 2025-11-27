"""
日志管理模块
提供统一的日志记录功能
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional
import os


class LogManager:
    """日志管理器"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化日志管理器"""
        if not self._initialized:
            self.logger = None
            self._initialized = True
    
    def setup_logger(
        self,
        name: str = "LLM-Local",
        log_level: str = "INFO",
        log_dir: str = "./logs",
        console_output: bool = True,
        file_output: bool = True,
    ):
        """
        设置日志记录器
        
        Args:
            name: 日志记录器名称
            log_level: 日志级别 (DEBUG/INFO/WARNING/ERROR/CRITICAL)
            log_dir: 日志文件目录
            console_output: 是否输出到控制台
            file_output: 是否输出到文件
        """
        # 创建日志记录器
        self.logger = logging.getLogger(name)
        
        # 设置日志级别
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR,
            "CRITICAL": logging.CRITICAL,
        }
        self.logger.setLevel(level_map.get(log_level.upper(), logging.INFO))
        
        # 清除已有的处理器
        self.logger.handlers.clear()
        
        # 创建格式化器
        console_formatter = logging.Formatter(
            '%(levelname)s - %(message)s'
        )
        
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 添加控制台处理器
        if console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
        
        # 添加文件处理器
        if file_output:
            # 确保日志目录存在
            log_path = Path(log_dir)
            log_path.mkdir(parents=True, exist_ok=True)
            
            # 创建日志文件名(按日期)
            log_file = log_path / f"llm-local_{datetime.now().strftime('%Y%m%d')}.log"
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(level_map.get(log_level.upper(), logging.INFO))
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
            
            self.logger.info(f"日志文件: {log_file}")
        
        # 防止日志传播到根记录器
        self.logger.propagate = False
        
        return self.logger
    
    def get_logger(self) -> logging.Logger:
        """获取日志记录器"""
        if self.logger is None:
            # 如果没有初始化，使用默认配置
            self.setup_logger()
        return self.logger
    
    def debug(self, message: str):
        """记录 DEBUG 级别日志"""
        self.get_logger().debug(message)
    
    def info(self, message: str):
        """记录 INFO 级别日志"""
        self.get_logger().info(message)
    
    def warning(self, message: str):
        """记录 WARNING 级别日志"""
        self.get_logger().warning(message)
    
    def error(self, message: str):
        """记录 ERROR 级别日志"""
        self.get_logger().error(message)
    
    def critical(self, message: str):
        """记录 CRITICAL 级别日志"""
        self.get_logger().critical(message)
    
    def log_model_info(self, model_id: str, backend: str, device: str):
        """记录模型加载信息"""
        self.info(f"模型信息 - ID: {model_id}, 后端: {backend}, 设备: {device}")
    
    def log_generation(self, prompt: str, response: str, tokens: int = None):
        """记录生成信息"""
        self.debug(f"生成请求 - 提示长度: {len(prompt)} 字符")
        self.debug(f"生成响应 - 响应长度: {len(response)} 字符")
        if tokens:
            self.debug(f"生成响应 - Token 数: {tokens}")
    
    def log_error_with_context(self, error: Exception, context: str = ""):
        """记录带上下文的错误"""
        self.error(f"{context} - 错误类型: {type(error).__name__}")
        self.error(f"{context} - 错误信息: {str(error)}")
        
        # 记录详细堆栈信息到文件
        import traceback
        self.debug(f"{context} - 堆栈跟踪:\n{traceback.format_exc()}")


class ChatLogger:
    """对话日志记录器 - 专门记录用户与AI的对话"""
    
    _instance = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化对话日志记录器"""
        if not self._initialized:
            self.chat_logger = None
            self.log_dir = "./logs"
            self.session_id = None
            self._initialized = True
    
    def setup(self, log_dir: str = "./logs") -> None:
        """
        设置对话日志记录器
        
        Args:
            log_dir: 日志目录
        """
        self.log_dir = log_dir
        
        # 创建对话日志记录器
        self.chat_logger = logging.getLogger("ChatHistory")
        self.chat_logger.setLevel(logging.INFO)
        self.chat_logger.handlers.clear()
        
        # 确保日志目录存在
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)
        
        # 创建对话日志文件（按日期）
        log_file = log_path / f"chat_history_{datetime.now().strftime('%Y%m%d')}.log"
        
        # 对话日志格式化器 - 更简洁的格式
        chat_formatter = logging.Formatter(
            '%(asctime)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(chat_formatter)
        self.chat_logger.addHandler(file_handler)
        
        # 防止日志传播
        self.chat_logger.propagate = False
        
        # 生成新的会话ID
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return log_file
    
    def start_session(self, model_id: str, system_prompt: str = None):
        """记录对话会话开始"""
        if self.chat_logger is None:
            self.setup()
        
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.chat_logger.info("=" * 60)
        self.chat_logger.info(f"[会话开始] Session ID: {self.session_id}")
        self.chat_logger.info(f"[模型] {model_id}")
        if system_prompt:
            self.chat_logger.info(f"[系统提示] {system_prompt}")
        self.chat_logger.info("-" * 60)
    
    def log_user_message(self, message: str):
        """记录用户消息"""
        if self.chat_logger is None:
            self.setup()
        self.chat_logger.info(f"[用户] {message}")
    
    def log_ai_response(self, response: str):
        """记录AI回复"""
        if self.chat_logger is None:
            self.setup()
        self.chat_logger.info(f"[AI] {response}")
    
    def log_chat_turn(self, user_message: str, ai_response: str):
        """记录一轮对话（用户消息+AI回复）"""
        self.log_user_message(user_message)
        self.log_ai_response(ai_response)
    
    def end_session(self, reason: str = "用户退出"):
        """记录对话会话结束"""
        if self.chat_logger is None:
            return
        self.chat_logger.info("-" * 60)
        self.chat_logger.info(f"[会话结束] 原因: {reason}")
        self.chat_logger.info("=" * 60)
        self.chat_logger.info("")  # 空行分隔不同会话


# 全局对话日志记录器实例
_chat_logger = ChatLogger()


def setup_chat_logger(log_dir: str = "./logs"):
    """设置对话日志记录器"""
    return _chat_logger.setup(log_dir)


def get_chat_logger() -> ChatLogger:
    """获取对话日志记录器"""
    return _chat_logger


# 全局日志管理器实例
_log_manager = LogManager()


def setup_logger(
    name: str = "LLM-Local",
    log_level: str = "INFO",
    log_dir: str = "./logs",
    console_output: bool = True,
    file_output: bool = True,
) -> logging.Logger:
    """
    设置日志记录器(全局函数)
    
    Args:
        name: 日志记录器名称
        log_level: 日志级别
        log_dir: 日志目录
        console_output: 是否输出到控制台
        file_output: 是否输出到文件
        
    Returns:
        日志记录器
    """
    return _log_manager.setup_logger(name, log_level, log_dir, console_output, file_output)


def get_logger() -> logging.Logger:
    """获取全局日志记录器"""
    return _log_manager.get_logger()


def log_system_info():
    """记录系统信息"""
    import platform
    logger = get_logger()
    
    logger.info("=" * 60)
    logger.info("系统信息")
    logger.info(f"操作系统: {platform.system()} {platform.release()}")
    logger.info(f"架构: {platform.machine()}")
    logger.info(f"Python 版本: {platform.python_version()}")
    logger.info(f"工作目录: {os.getcwd()}")
    logger.info("=" * 60)
