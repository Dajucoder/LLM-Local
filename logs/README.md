# 日志目录

此目录用于存储系统运行日志和对话历史。

## 日志文件类型

| 文件类型 | 命名格式 | 说明 |
|---------|---------|------|
| 系统日志 | `llm-local_YYYYMMDD.log` | 系统运行、模型加载、错误信息 |
| 对话日志 | `chat_history_YYYYMMDD.log` | 用户与 AI 的对话记录 |

## 示例

- `llm-local_20251127.log` - 2025年11月27日的系统日志
- `chat_history_20251127.log` - 2025年11月27日的对话历史

## 日志级别

- **DEBUG**: 详细的调试信息
- **INFO**: 一般信息，程序正常运行的记录
- **WARNING**: 警告信息，不影响程序运行
- **ERROR**: 错误信息，可能影响某些功能
- **CRITICAL**: 严重错误，可能导致程序崩溃

## 日志内容

### 系统日志 (llm-local_*.log)
- 系统启动和关闭信息
- 模型加载过程
- 设备检测结果
- 生成请求和响应(DEBUG 模式)
- 错误和异常信息

### 对话日志 (chat_history_*.log)
- 会话开始/结束时间
- 使用的模型和系统提示
- 每轮对话的用户输入和 AI 回复

## 查看日志

```bash
# 查看今天的系统日志
cat logs/llm-local_$(date +%Y%m%d).log

# 查看今天的对话历史
cat logs/chat_history_$(date +%Y%m%d).log

# 实时跟踪日志
tail -f logs/llm-local_$(date +%Y%m%d).log

# 使用日志工具
python view_logs.py list
python view_logs.py view
```

## 配置日志

可以在 `config/config.yaml` 中配置日志:

```yaml
logging:
  log_dir: "./logs"          # 日志目录
  console_output: true       # 是否输出到控制台
  file_output: true          # 是否输出到文件
  log_generation: false      # 是否记录详细的生成信息

advanced:
  log_level: "INFO"          # 日志级别
```

## 启用调试模式

启动时添加 `--debug` 参数:

```bash
python main.py --debug
```

这将启用 DEBUG 级别的日志，记录更详细的信息。

## 日志清理

日志文件会占用磁盘空间，建议定期清理:

```bash
# 删除所有日志
rm -f logs/*.log

# 删除 7 天前的日志
find logs -name "*.log" -mtime +7 -delete

# 删除特定日期的日志
rm -f logs/llm-local_20251120.log
```

## 查看日志

### 实时查看日志

```bash
tail -f logs/llm-local_$(date +%Y%m%d).log
```

### 搜索错误

```bash
grep "ERROR" logs/*.log
grep "CRITICAL" logs/*.log
```

### 查看特定模块的日志

```bash
grep "pytorch_inference" logs/*.log
grep "mlx_inference" logs/*.log
```

## 注意事项

1. 日志文件包含敏感信息(如提示词、响应内容)，请妥善保管
2. DEBUG 模式会记录大量信息，日志文件会增长很快
3. 生产环境建议使用 INFO 或 WARNING 级别
4. 定期清理旧日志以节省磁盘空间
