# 模型存储说明

## 概述

LLM-Local 将模型存储在项目的 `models/hub/` 目录中，便于管理和迁移。

## 模型存储位置

- **项目模型目录**: `./models/hub/`
- 所有下载的模型都会保存在此目录
- 支持离线运行已下载的模型

## 离线使用

### 检查已下载的模型

```bash
# 查看已下载的模型
python check_cache.py

# 或直接查看目录
ls -la models/hub/
```

### 离线运行

已下载的模型会优先从本地加载，无需联网：

```bash
# 断开网络后也能运行
./run.sh
```

系统会自动：
1. 检查本地缓存是否有模型
2. 如果有，直接从本地加载（完全离线）
3. 如果没有，从 HuggingFace 下载

## 迁移旧模型（可选）

如果你之前下载的模型在系统默认缓存目录（`~/.cache/huggingface/hub/`），可以使用迁移工具：

```bash
python move_models.py
```

工具会:
1. 自动扫描系统缓存目录中的所有模型
2. 显示模型列表和大小
3. 让你选择要移动的模型
4. 将模型移动到 `./models/` 目录

**示例输出**:
```
======================================================================
🔄 HuggingFace 模型迁移工具
======================================================================

📂 HuggingFace 缓存目录: /Users/xxx/.cache/huggingface

找到 1 个已下载的模型:

1. Qwen/Qwen2.5-1.5B-Instruct
   大小: 3089.45 MB
   路径: /Users/xxx/.cache/huggingface/hub/models--Qwen--Qwen2.5-1.5B-Instruct

📁 目标目录: /Users/xxx/LLM-Local/models

选择要移动的模型:
  - 输入模型编号 (例如: 1)
  - 输入 'all' 移动所有模型
  - 输入 'q' 退出

请选择: 1
```

### 方案 2: 手动移动模型

```bash
# 查看已下载的模型
ls -la ~/.cache/huggingface/hub/

# 移动到项目目录
mv ~/.cache/huggingface/hub/models--Qwen--Qwen2.5-1.5B-Instruct \
   ./models/hub/
```

## 技术说明

系统使用 `huggingface_hub.snapshot_download()` 明确指定下载目录：

```python
from huggingface_hub import snapshot_download

# 下载到指定目录
local_path = snapshot_download(
    model_id,
    cache_dir="./models/hub",  # 明确指定目录
)

# 使用本地路径加载
model, tokenizer = load(local_path)
```

这确保了：
1. 新下载的模型保存到 `models/hub/`
2. 已下载的模型从本地加载，无需联网
3. 支持完全离线运行

## 验证模型位置

### 检查项目 models 目录

```bash
ls -la models/hub/
```

**应该看到**:
```
models--Qwen--Qwen2.5-1.5B-Instruct/
```

### 使用检查工具

```bash
python check_cache.py
```

## 目录结构说明

HuggingFace 使用特殊的目录命名格式:

```
models/
└── hub/                                      # HuggingFace 缓存目录
    └── models--Qwen--Qwen2.5-1.5B-Instruct/  # 模型存储目录
        ├── blobs/                             # 实际文件存储
        │   ├── abc123...                      # model.safetensors
        │   ├── def456...                      # tokenizer.json
        │   └── ...
        ├── snapshots/
        │   └── xxx.../                        # 版本快照 (符号链接)
        │       ├── config.json -> ../../blobs/...
        │       ├── tokenizer.json -> ../../blobs/...
        │       ├── model.safetensors -> ../../blobs/...
        │       └── ...
        └── refs/
            └── main                           # 指向当前版本
```

**命名规则**:
- `Qwen/Qwen2.5-1.5B-Instruct` → `models--Qwen--Qwen2.5-1.5B-Instruct`
- 斜杠 `/` 替换为 `--`
- 前缀 `models--`

## 常见问题

### Q: 模型下载到哪里了？

A: 查看 `models/hub/` 目录，或运行 `python check_cache.py`。

### Q: 如何完全离线运行？

A: 只要模型已下载到 `models/hub/`，系统会自动优先使用本地文件，无需联网。

### Q: 之前下载的模型在系统缓存怎么办？

A: 运行 `python move_models.py` 迁移到项目目录。

### Q: 如何确认使用的是本地模型？

A: 查看日志，会显示：
```
INFO - ✅ 找到本地模型: Qwen/Qwen2.5-1.5B-Instruct
INFO - 本地模型路径: /Users/xxx/LLM-Local/models/hub/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/xxx
INFO - ✅ 成功从本地加载模型
```

### Q: 多个项目共享模型怎么办?

A: 可以修改 `config/config.yaml`:
```yaml
advanced:
  cache_dir: "/path/to/shared/models"  # 使用绝对路径
```

## 磁盘空间管理

### 查看模型占用空间

```bash
# 项目目录
du -sh models/

# 系统缓存
du -sh ~/.cache/huggingface/
```

### 清理策略

1. **仅保留项目模型**:
```bash
# 移动到项目后删除系统缓存
python move_models.py
rm -rf ~/.cache/huggingface/hub/
```

2. **保留系统缓存作为备份**:
```bash
# 复制而不是移动
cp -r ~/.cache/huggingface/hub/models--xxx ./models/
```

## 最佳实践

### 首次使用

1. 运行 `./run.sh` 下载模型
2. 运行 `python move_models.py` 迁移模型
3. 删除系统缓存(可选)

### 添加新模型

现在直接运行即可,会自动下载到 `./models/`:

```bash
python main.py --model "Qwen/Qwen2.5-7B-Instruct"
```

### 多项目共享

使用符号链接或配置共享目录:

```bash
# 方式1: 符号链接
ln -s /path/to/shared/models ./models

# 方式2: 修改配置
# 编辑 config/config.yaml 中的 cache_dir
```

## 技术细节

### 环境变量优先级

HuggingFace 使用以下环境变量(按优先级):

1. `HF_HOME` - HuggingFace 主目录
2. `TRANSFORMERS_CACHE` - Transformers 缓存
3. `HF_DATASETS_CACHE` - 数据集缓存
4. 默认: `~/.cache/huggingface/`

### 代码修复说明

**修复前**:
```python
from mlx_lm import load  # 导入时就读取环境变量

def __init__(...):
    os.environ['HF_HOME'] = cache_dir  # 太晚了
    self.model = load(...)
```

**修复后**:
```python
# 不在文件顶部导入

def __init__(...):
    os.environ['HF_HOME'] = cache_dir  # 先设置
    
def _load_model(self):
    from mlx_lm import load  # 延迟导入
    self.model = load(...)  # 环境变量已生效
```

## 相关文件

- `move_models.py` - 模型迁移工具
- `src/inference/mlx_inference.py` - MLX 推理引擎
- `src/inference/pytorch_inference.py` - PyTorch 推理引擎
- `config/config.yaml` - 缓存目录配置
