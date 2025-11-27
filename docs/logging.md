# 日志功能文档

## 概述

LLM-Local 提供了完整的日志记录功能,可以记录系统运行的所有重要事件,帮助你:

- 📝 追踪系统运行状态
- 🐛 调试和排查问题
- 📊 分析使用情况
- 🔍 审计操作记录
- 💬 保存对话历史

## 日志类型

系统提供两种类型的日志:

| 日志类型 | 文件名格式 | 内容 |
|---------|-----------|------|
| 系统日志 | `llm-local_YYYYMMDD.log` | 系统运行、模型加载、错误信息等 |
| 对话日志 | `chat_history_YYYYMMDD.log` | 用户与 AI 的完整对话记录 |

## 日志配置

### 配置文件

在 `config/config.yaml` 中配置日志:

```yaml
logging:
  # 日志目录
  log_dir: "./logs"
  
  # 是否输出到控制台
  console_output: true
  
  # 是否输出到文件
  file_output: true
  
  # 是否记录详细的生成信息 (prompt/response)
  log_generation: false

advanced:
  # 日志级别 (DEBUG / INFO / WARNING / ERROR / CRITICAL)
  log_level: "INFO"
```

### 日志级别说明

| 级别 | 说明 | 用途 |
|------|------|------|
| DEBUG | 详细的调试信息 | 开发和深度调试 |
| INFO | 一般信息 | 正常运行记录 |
| WARNING | 警告信息 | 潜在问题 |
| ERROR | 错误信息 | 功能异常 |
| CRITICAL | 严重错误 | 系统崩溃 |

## 日志内容

### 记录的信息

1. **系统信息**
   - 操作系统和架构
   - Python 版本
   - 工作目录

2. **设备信息**
   - 检测到的硬件
   - 选择的后端(MLX/PyTorch)
   - 设备类型(MPS/CUDA/CPU)

3. **模型加载**
   - 模型 ID
   - 缓存目录
   - 加载状态和耗时

4. **生成请求**(DEBUG 模式)
   - 提示词长度
   - Token 数量
   - 生成参数
   - 响应长度

5. **错误和异常**
   - 错误类型和消息
   - 堆栈跟踪
   - 上下文信息

### 日志格式

**控制台输出**(简洁格式):
```
INFO - 模型加载成功
ERROR - 模型加载失败: Connection timeout
```

**文件输出**(详细格式):
```
2025-11-27 14:30:15 - LLM-Local - INFO - pytorch_inference.py:85 - 模型加载成功 - 设备: mps, 数据类型: torch.float16
2025-11-27 14:30:20 - LLM-Local - ERROR - pytorch_inference.py:92 - 模型加载失败: Connection timeout
```

## 使用方法

### 启用调试模式

启动时添加 `--debug` 参数:

```bash
python main.py --debug
```

这将:
- 设置日志级别为 DEBUG
- 记录详细的执行信息
- 包含 token 数量、参数等

### 查看日志

#### 实时查看

```bash
# 实时跟踪最新日志
tail -f logs/llm-local_$(date +%Y%m%d).log

# 只看错误
tail -f logs/llm-local_$(date +%Y%m%d).log | grep ERROR
```

#### 使用日志工具

```bash
# 列出所有日志文件
python view_logs.py list

# 查看最新日志(最后50行)
python view_logs.py view

# 查看最后 100 行
python view_logs.py view -n 100

# 只查看错误
python view_logs.py view --level ERROR

# 搜索关键词
python view_logs.py view --search "模型加载"

# 查看指定日志文件
python view_logs.py view logs/llm-local_20251127.log
```

### 分析日志

```bash
# 分析最新日志
python view_logs.py analyze

# 输出示例:
# ======================================================================
# 📊 日志统计: llm-local_20251127.log
# ======================================================================
# 
# 总行数: 1234
# 
# 日志级别分布:
#   DEBUG     :    456 ( 37.0%)
#   INFO      :    678 ( 54.9%)
#   WARNING   :     80 (  6.5%)
#   ERROR     :     20 (  1.6%)
#   CRITICAL  :      0 (  0.0%)
```

### 清理日志

```bash
# 预览要删除的文件(7天前)
python view_logs.py clean --days 7

# 实际删除
python view_logs.py clean --days 7 --execute

# 删除 30 天前的日志
python view_logs.py clean --days 30 --execute
```

## 常见场景

### 1. 调试模型加载问题

```bash
# 启用调试模式
python main.py --debug

# 查看详细日志
python view_logs.py view --search "模型加载"
```

### 2. 查找错误原因

```bash
# 只看错误日志
python view_logs.py view --level ERROR

# 分析错误频率
python view_logs.py analyze
```

### 3. 监控系统运行

```bash
# 实时监控
tail -f logs/llm-local_$(date +%Y%m%d).log
```

### 4. 追踪特定请求

在 DEBUG 模式下,每个生成请求都会记录:

```
DEBUG - 生成请求 - 提示长度: 45 字符
DEBUG - 输入 token 数: 12
DEBUG - 生成 token 数: 87
DEBUG - 生成响应 - 响应长度: 234 字符
```

## 高级功能

### 程序化访问日志

```python
from src.utils.logger import get_logger

logger = get_logger()

# 记录不同级别的日志
logger.debug("详细调试信息")
logger.info("一般信息")
logger.warning("警告信息")
logger.error("错误信息")
logger.critical("严重错误")
```

### 自定义日志格式

编辑 `src/utils/logger.py` 中的格式化器:

```python
console_formatter = logging.Formatter(
    '%(levelname)s - %(message)s'
)

file_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
```

## 最佳实践

### 开发阶段

- 使用 DEBUG 级别
- 启用详细日志
- 实时查看日志文件

```bash
python main.py --debug
```

### 生产环境

- 使用 INFO 或 WARNING 级别
- 定期清理旧日志
- 监控错误日志

```yaml
advanced:
  log_level: "INFO"
```

### 日志管理

1. **定期清理**: 建议保留 7-30 天的日志
2. **备份重要日志**: 在删除前备份包含错误的日志
3. **监控磁盘空间**: DEBUG 模式日志增长快

## 隐私和安全

### 注意事项

1. **敏感信息**: 日志可能包含提示词和响应内容
2. **访问控制**: 限制日志文件的访问权限
3. **数据清理**: 定期删除包含敏感信息的日志

### 建议

- 不在生产环境启用 `log_generation`
- 不要将日志文件提交到版本控制
- 使用 INFO 级别,避免记录详细内容

## 故障排查

### 日志文件未创建

**检查**:
1. 日志目录是否存在且有写权限
2. 配置文件中的 `file_output` 是否为 true

```bash
ls -ld logs/
python -c "import os; print(os.access('logs', os.W_OK))"
```

### 日志太多/太大

**解决**:
1. 降低日志级别(INFO → WARNING)
2. 关闭详细生成日志
3. 定期清理旧日志

```bash
python view_logs.py clean --days 3 --execute
```

### 找不到特定日志

**技巧**:
```bash
# 搜索所有日志文件
grep -r "关键词" logs/

# 查找最近的错误
find logs -name "*.log" -exec grep -l "ERROR" {} \;
```

## 参考

- [日志目录 README](../logs/README.md)
- [配置文件示例](../config/config.yaml)
- [日志查看工具](../view_logs.py)

## 对话日志功能

### 功能说明

对话日志会自动记录每次交互式对话的完整内容，包括：
- 会话开始时间和 Session ID
- 使用的模型
- 系统提示词
- 每轮对话的用户输入和 AI 回复
- 会话结束原因

### 对话日志格式

```
============================================================
2025-11-27 23:30:00 | [会话开始] Session ID: 20251127_233000
2025-11-27 23:30:00 | [模型] Qwen/Qwen2.5-1.5B-Instruct
2025-11-27 23:30:00 | [系统提示] 你是一个基于 Apple MLX 框架运行的高效 AI 助手。
------------------------------------------------------------
2025-11-27 23:30:05 | [用户] 你好
2025-11-27 23:30:08 | [AI] 你好！有什么我可以帮助你的吗？
2025-11-27 23:31:00 | [用户] 用Python写一个Hello World
2025-11-27 23:31:05 | [AI] 当然！这是一个简单的 Python Hello World 程序：

print("Hello, World!")

运行这行代码，你将在控制台看到输出 "Hello, World!"。
------------------------------------------------------------
2025-11-27 23:35:00 | [会话结束] 原因: 用户主动退出
============================================================
```

### 查看对话历史

```bash
# 查看今天的对话历史
cat logs/chat_history_$(date +%Y%m%d).log

# 搜索特定对话内容
grep "Python" logs/chat_history_*.log

# 实时查看对话记录
tail -f logs/chat_history_$(date +%Y%m%d).log
```

### 禁用对话日志

如果不想记录对话，可以在代码中设置 `log_chat=False`：

```python
# MLX
inference.interactive_chat(log_chat=False)

# PyTorch  
inference.interactive_chat(log_chat=False)
```

### 程序化使用对话日志

```python
from src.utils.logger import get_chat_logger, setup_chat_logger

# 设置对话日志
setup_chat_logger("./logs")
chat_logger = get_chat_logger()

# 开始会话
chat_logger.start_session("Qwen/Qwen2.5-1.5B-Instruct", "你是一个AI助手")

# 记录对话
chat_logger.log_user_message("你好")
chat_logger.log_ai_response("你好！有什么可以帮助你的？")

# 或者一次记录一轮对话
chat_logger.log_chat_turn("用户消息", "AI回复")

# 结束会话
chat_logger.end_session("用户退出")
```
