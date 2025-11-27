# 更新日志

所有重要的项目更改都会记录在这个文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/),
项目遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [未发布]

### 计划中
- [ ] Web UI 界面
- [ ] API 服务器模式
- [ ] 模型微调支持
- [ ] 向量数据库集成
- [ ] RAG (检索增强生成) 支持

## [0.1.0] - 2025-11-27

### 新增
- ✨ 初始版本发布
- ✨ 支持 PyTorch 推理引擎 (CUDA/MPS/CPU)
- ✨ 支持 MLX 推理引擎 (Apple Silicon 优化)
- ✨ 自动设备检测和后端选择
- ✨ 配置文件支持 (YAML)
- ✨ 多轮对话功能
- ✨ 流式输出支持 (MLX)
- ✨ 命令行界面
- ✨ Python API
- 📚 完整的文档和示例

### 支持的模型
- Qwen2.5 系列 (1.5B / 3B / 7B / 14B)
- Llama 3.2 系列
- 其他 HuggingFace 兼容模型

### 支持的平台
- macOS (Apple Silicon / Intel)
- Linux (CUDA / CPU)
- Windows (CUDA / CPU)

---

## 版本说明

### 版本号格式
- **主版本号**: 不兼容的 API 变更
- **次版本号**: 向后兼容的功能新增
- **修订号**: 向后兼容的问题修正

### 变更类型
- **新增 (Added)**: 新功能
- **变更 (Changed)**: 现有功能的变更
- **弃用 (Deprecated)**: 即将移除的功能
- **移除 (Removed)**: 已移除的功能
- **修复 (Fixed)**: Bug 修复
- **安全 (Security)**: 安全相关的修复
